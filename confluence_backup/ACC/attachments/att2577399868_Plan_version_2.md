# TranscodeMLX — Version 2 Specification

## Context & goals

v1 ships a working linear pipeline: import → transcribe (whisper.cpp) → edit →
translate (MLX/Qwen, one target language) → export. v2 broadens it on four axes:

1. **Alternative transcription backend** — Apple **Speech** framework alongside whisper.cpp.
2. **Alternative translation backend** — Apple **Translation** framework alongside MLX/Qwen.
3. **Multiple translation languages per project**, navigable in the UI.
4. **Two-window UI** — a launcher (new/open/recents) and a project window with a
   full-height sidebar, an embedded video player, and a side-by-side subtitle list.
5. **Video ⇄ subtitle sync** and an **on-video subtitle overlay**.

### Confirmed product decisions
| # | Decision |
|---|----------|
| D1 | Engine selection: a backend **picker at the transcribe step and in the translate sheet**, pre-filled from a **Settings default**. |
| D2 | Apple Translation has no cross-cue context → **join each sentence-block, translate as one, re-split onto cues by character proportion**. |
| D3 | **Transcription runs inside the project window** (the launcher only picks the video). |
| D4 | The player's subtitle overlay **follows the sidebar's active language** (Original or a translated language). |

Unchanged from v1: macOS 26 / Apple Silicon, 100% on-device, unsandboxed (local
testing), xcodegen-generated project, whisper.cpp via vendored xcframework,
MLX via `mlx-swift-examples` 2.29.1.

---

## Architecture changes

- **Domain becomes multi-language.**
  - `SubtitleCue.translatedLines: [String]?` → `translations: [String: [String]]` (keyed by language code).
  - `SubtitleDocument.targetLanguage: Language?` → `targetLanguages: [Language]` (ordered).
  - `ProjectFile` bumps **v1 → v2** with transparent migration of old files.
- **Backends sit behind the existing protocols**, mirroring the v1
  `TranslationKit`(pure) + `MLXTranslation`(backend) split:
  - Extract **`TranscriptionKit`** (pure protocol/types/converter). `WhisperEngine` and a new **`AppleSpeechEngine`** depend on it.
  - Add **`AppleTranslate`** (Apple Translation backend; bound to a SwiftUI `TranslationSession`).
- **Two windows:** a singleton **launcher** `Window` + a **project**
  `WindowGroup(for: ProjectRef)`, bridged by an in-memory `ProjectRegistry`.
- **`ProjectViewModel`** is the project-window hub (absorbs v1
  ImportViewModel/TranscribeViewModel/EditorViewModel); **`PlayerController`** owns the `AVPlayer` + time sync.

---

## Phase V2-P1 — Multi-language domain model + migration

`Packages/SubtitleDomain/.../{SubtitleCue,SubtitleDocument,ProjectFile}.swift`,
`Packages/SRTKit/.../{SRTWriter,SubtitleEditing}.swift`.

- `SubtitleCue`: `var translations: [String: [String]]` (default `[:]`); helpers `translation(for: Language) -> [String]?`, `setTranslation(_:for:)`.
- `SubtitleDocument`: `var targetLanguages: [Language]`; `hasTranslation(for:) -> Bool`, `hasAnyTranslation`.
- `ProjectFile`: `currentVersion = 2`; `decoded(from:)` peeks `version` — v1 decodes a private `LegacyProjectFile` and migrates (`translations[targetLanguage.code] = translatedLines`, `targetLanguages = [targetLanguage]`); v2 decodes directly.
- `SRTKit.writeSRT(_:mode:language:)` and `preflight(_:mode:language:)` gain `language: Language?`; `.translation`/`.bilingual` read `cue.translation(for: language)`.
- `SubtitleEditing.split/merge`: keep dropping **all** translations (structural edits invalidate them).
- **Tests:** multi-translation round-trip; v1→v2 migration; per-language SRT; update tests hardcoding `translatedLines`/`targetLanguage`.

## Phase V2-P2 — TranscriptionKit + Apple Speech backend

New **`Packages/TranscriptionKit`** (deps SubtitleDomain, SRTKit). Move from
WhisperEngine: protocol, `WhisperSegment`→**`TranscriptionSegment`**,
`TranscriptionResult`, `SegmentToCueConverter`.

- Protocol drops the whisper-specific `modelURL`:
  ```swift
  func prepare(progressHandler: @Sendable @escaping (Double) -> Void) async throws
  func transcribe(audioURL: URL, language: String?,
                  onSegment: @Sendable @escaping (TranscriptionSegment) -> Void,
                  onProgress: @Sendable @escaping (Double) -> Void) async throws -> TranscriptionResult
  ```
- `WhisperEngine` depends on TranscriptionKit; `WhisperCppEngine.prepare()` resolves/downloads its model via `ModelStore` internally. `AudioExtractor` stays here.
- New **`Packages/AppleSpeechEngine`**: `AppleSpeechTranscriptionEngine` using macOS 26 **`SpeechAnalyzer` + `SpeechTranscriber`** — feed the 16 kHz WAV as `AVAudioFile`, map timed results (`audioTimeRange`) to `TranscriptionSegment`, reuse `SegmentToCueConverter`. `prepare()` does authorization + locale-asset install. Needs `NSSpeechRecognitionUsageDescription`.
  - **Verify during impl:** exact SpeechAnalyzer API + asset-install calls; design stays behind the protocol so it's swappable.
- **Tests:** converter (renamed type); gated Apple Speech integration test.

## Phase V2-P3 — Multi-target translation + Apple Translation backend

`Packages/MLXTranslation/Sources/TranslationKit/*`; new **`Packages/AppleTranslate`**.

- TranslationKit: `BlockResplitter` (join lines; re-split a translated string into N parts by source-line char proportion at word boundaries) — tested.
- Generalize the core so both backends share grouping + dict-writing:
  `applyTranslations(to:target:groupTranslate:(TranslationBlock) async throws -> [String], progress:)` writes `cue.translations[target.code]` and appends `targetLanguages`. MLX path: `groupTranslate = engine.translate(block:…)`.
- **`AppleTranslate`** (imports `Translation` + SwiftUI): a hidden host applying `.translationTask(config){ session in … }` to capture the `TranslationSession`, plus `AppleTranslationRunner.translate(document:to:session:progress:)` calling `applyTranslations` with `groupTranslate = { block in BlockResplitter.resplit(try await session.translations(from:[joined]), into: block.lines) }`.
- **Tests:** BlockResplitter; multi-target `applyTranslations` with `MockTranslationEngine`; gated Apple Translation integration test.

## Phase V2-P4 — Two-window scenes + project registry

`App/TranscodeMLX/TranscodeMLXApp.swift`; new `ProjectRef.swift`,
`ProjectRegistry.swift`, `LauncherView.swift`; extend `AppSettings.swift`;
remove `RootView`/`AppModel`.

- `enum ProjectRef: Codable, Hashable { case file(URL); case transient(UUID) }`.
- `@MainActor @Observable ProjectRegistry` (environment): `makeTransient(videoURL:) -> ProjectRef`, `resolve(_:) -> ProjectViewModel` (lazy-loads file projects).
- Scenes: `Window("TranscodeMLX", id:"launcher"){ LauncherView() }`, `WindowGroup(for: ProjectRef.self){ $ref in ProjectWindowView(ref:) }`, `Settings{ SettingsView() }`.
- `LauncherView`: New project (pick video → transient → `openWindow(value:)`), Open project… (`.file(url)`), recent-projects list.
- `AppSettings`: `recentProjectURLs: [URL]` (MRU, cap ~10, prune missing); record on open/save.

## Phase V2-P5 — Project window UI (sidebar + multi-language list)

New `ProjectWindowView.swift`, `ProjectViewModel.swift`, `CueListView.swift`;
reuse v1 `CueRowView` patterns; engine pickers.

- `ProjectViewModel` hub: `SubtitleDocument`, `UndoManager`, `selectedLanguage`, transcription + translation orchestration, editing ops, `PlayerController`. Engine defaults from `AppSettings`.
- `NavigationSplitView`:
  - **Sidebar (full height):** "Original"; "Translations" section per `targetLanguages`; "+ Add translation" → translate sheet (engine + target pickers). Selection sets `selectedLanguage`.
  - **Detail:** video player on top + cue list below.
- **Cue list:** #, start, end, **Original** + **active translation** side by side; inline editing + per-cue regenerate for the active language.
- **In-window transcription:** untranscribed project → Original detail shows engine picker + language + Start, streams cues live, then reveals player + list.

## Phase V2-P6 — Embedded player + two-way sync + overlay

New `PlayerController.swift`, `VideoPlayerView.swift`; pure `activeCueIndex` helper.

- `@MainActor @Observable PlayerController`: `AVPlayer(url: videoURL)`, `currentTime`, `seek(to:)`, play/pause; `addPeriodicTimeObserver` (~0.1 s).
- Pure `activeCueIndex(at:cues:) -> Int?` (start ≤ t < end) — **unit-tested**.
- Video→list: highlight + throttled `ScrollViewProxy.scrollTo` while playing. List→video: row click → `seek(to: CMTime(seconds: cue.start, preferredTimescale: 600))`.
- AVKit `VideoPlayer(player:)` full width, `.overlay(alignment:.bottom)` showing the active cue in `selectedLanguage`.

## Phase V2-P7 — Settings, config, verify

- `SettingsView`: default transcription + translation engine pickers (persist via `AppSettings`); keep model management.
- `project.yml`: add `NSSpeechRecognitionUsageDescription`; register `TranscriptionKit`, `AppleSpeechEngine`, `AppleTranslate` packages + app-target products; sandbox stays off. `xcodegen generate`.
- Update `IMPLEMENTATION_PLAN.md` and `MANUAL_TESTING.md`.

---

## Reuse (don't rebuild)
`SegmentToCueConverter` (42×2 + timing) for both transcription backends;
`SentenceGrouper` + `SubtitleTranslator` grouping; `ModelStore` /
`HuggingFaceModelCache` / Settings model mgmt; `AudioExtractor` (AVURLAsset) and
the document's `videoURL`; `FilePanels`; v1 `CueRowView` commit-on-blur editing;
the `UndoManager` snapshot pattern.

## Verification
- **Unit tests** per package: migration round-trip, per-language SRT, BlockResplitter, multi-target translator, `activeCueIndex`, converter.
- **Gated integration tests** (env flag like `RUN_MLX_INTEGRATION`): Apple Speech + Apple Translation on a short clip; existing whisper/MLX gates still pass.
- **Build:** `xcodegen generate` then `xcodebuild -scheme TranscodeMLX -destination 'platform=macOS,arch=arm64'`.
- **Manual happy path:** launcher → New project → in-window transcription (both engines) → translate to two languages (both engines) → sidebar switches language and list column + player overlay follow → scrub highlights/scrolls the active cue → click cue seeks video → export per-language + bilingual SRT → save, reopen from recents → confirm a v1 `.transcodeproj` opens via migration.
