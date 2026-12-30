# Building a macOS MLX App with SDD, Claude CLI, and Skills

## 1. Overview
This tutorial documents, end-to-end, how to build a macOS SwiftUI app for:
- video subtitle transcription with whisper.cpp
- context-aware subtitle translation with MLX
- subtitle editing and SRT export

The process follows SDD (Spec-Driven Development) using Claude CLI prompt iterations and Skills.

This document is based on the real prompt flow in `ClaudeCLI/001*` to `ClaudeCLI/015*`, plus screenshots from:
- `TerminalCLI/`
- `XCode_Screen/`

## 2. What Was Built
App capabilities implemented through phases:
- Import video/audio files
- Extract audio to 16kHz mono PCM WAV
- Transcribe with whisper.cpp (language select or auto-detect)
- Enforce subtitle constraints (max 42 chars per line, max 2 lines per cue)
- Edit cues with split/merge/timing changes and undo/redo
- Translate with MLX (Qwen2.5-7B-Instruct-4bit)
- Edit translations side-by-side
- Export SRT (original, translation, bilingual with fallback)
- Save/load project files
- Model management and settings

## 3. SDD Workflow Used
The project followed this SDD sequence:
1. Start with strict planning only (no code).
2. Produce requirements analysis, architecture, roadmap.
3. Resolve open decisions.
4. Execute implementation by phases.
5. Validate each phase with tests and build checks.
6. Finish with polish, hardening, and manual QA checklist.

## 4. Prompt Timeline (ClaudeCLI 001 to 015)

### 4.1 Prompt 001 - Pre-prompt guardrails
File: `ClaudeCLI/001-pre-prompt.txt`

Purpose:
- Force a greenfield mindset.
- Prevent premature coding.
- Require: requirements, architecture, roadmap first.

Key instruction:
- "Do not write code yet."

### 4.2 Prompt 002 - Initial product request
File: `ClaudeCLI/002-Initial_project_prompt.txt`

Purpose:
- Define product behavior in detail:
  - Transcribe video audio to SRT
  - Language select/auto-detect (en, pt-BR, es)
  - Max 42 chars/line and max 2 lines/cue
  - UI for editing subtitle text and timestamps
  - Translation step using MLX model
  - Context-aware translation across sentence boundaries

### 4.3 Prompt 003/004 - Planning output from Claude
Files:
- `ClaudeCLI/003-claude resposta 1.txt`
- `ClaudeCLI/004-claude resposta 2.txt`

Output produced:
- Full requirements analysis (functional + non-functional)
- High-level architecture and module map
- Concurrency model
- Persistence model
- Error handling strategy
- Testing strategy
- Multi-phase implementation roadmap
- Open questions to lock decisions before coding

### 4.4 Prompt 005 - Decision lock-in
File: `ClaudeCLI/005-respostas-as-questoes.txt`

Decisions finalized:
- macOS target: macOS 26
- MLX integration: pure Swift (`mlx-swift` + `mlx-swift-examples`)
- Default translation model: `mlx-community/Qwen2.5-7B-Instruct-4bit`
- Whisper: `large-v3-turbo` + background auto-download
- Distribution: local testing only
- Bilingual SRT: original line 1 + translation line 2, fallback to dual files when needed

### 4.5 Prompt 006 - Roadmap update after decisions
File: `ClaudeCLI/006-claude resposta 3.txt`

Adjustments:
- Added automatic model download behavior
- Removed distribution/notarization overhead
- Kept full phased execution, with smaller scope in polish/distribution tasks

### 4.6 Prompt 007 to 010 - Phase 0 to Phase 3 execution
Files:
- `ClaudeCLI/007-claude resposta 4.txt`
- `ClaudeCLI/008-claude resposta 5.txt`
- `ClaudeCLI/009-claude resposta 6 - Phase 2.txt`
- `ClaudeCLI/010-claude resposta 7 - Phase 3.txt` (empty)

Summary:
- Project scaffolded with XcodeGen and Swift packages
- Environment/toolchain prepared
- Domain and SRT foundations implemented
- Import + extraction + transcription flows established

Note:
- `010` is empty in this artifact set.

### 4.7 Prompt 011 - Phase 4 (Editor)
File: `ClaudeCLI/011-claude resposta 8 - Phase 4.txt`

Implemented:
- Cue editing operations (split, merge, timing edits)
- Undo/redo
- Project save/load
- SRT export improvements

### 4.8 Prompt 012 - Phase 5 (MLX translation engine)
File: `ClaudeCLI/012-claude resposta 9 - Phase 5.txt`

Implemented:
- Translation pipeline (`TranslationKit`)
- Sentence grouping logic for context-aware translation
- Prompt builder + structured response parser
- MLX engine integration with `ChatSession`
- Real integration testing notes and Metal/metallib caveats for CLI tests

### 4.9 Prompt 013 - Phase 6 (Translation UI + export)
File: `ClaudeCLI/013-claude resposta 10 - Phase 6.txt`

Implemented:
- Translation sheet/UI
- Side-by-side editor (original + translation)
- Per-cue regenerate translation
- Export menu variants (original/translation/bilingual)

### 4.10 Prompt 014 - Phase 7 (Polish)
File: `ClaudeCLI/014-Claude resposta 11 - Phase 7.txt`

Implemented:
- Settings view
- Model disk usage and delete actions
- Memory-pressure handling and model unload
- Accessibility labels
- Last project restore behavior

### 4.11 Prompt 015 - Next iteration seed
File: `ClaudeCLI/015-Prompt Version 2`

Observed content:
- Starts a "version 2" planning request.
- Useful as handoff point for future iteration.

## 5. Skills Used and Why

## 5.1 Skill: grill-with-docs
Path: `Skills/grill-with-docs/`

What it contributed:
- Disciplined questioning before implementation
- Clarification of terminology and architecture choices
- Structured decision capture style
- Guidance for maintaining domain context and ADR quality

Related references:
- `Skills/grill-with-docs/SKILL.md`
- `Skills/grill-with-docs/CONTEXT-FORMAT.md`
- `Skills/grill-with-docs/ADR-FORMAT.md`

How to apply in this workflow:
1. Use it after initial requirements.
2. Challenge ambiguous terms (cue, sentence, translation, piece).
3. Lock decisions that are hard to reverse.
4. Keep reasoning explicit for future phases.

## 5.2 Skill: tdd
Path: `Skills/tdd/`

What it contributed:
- Red -> Green -> Refactor flow
- One behavior at a time (vertical slices)
- Public-interface-focused testing
- Mocking only at system boundaries

Related references:
- `Skills/tdd/SKILL.md`
- `Skills/tdd/tests.md`
- `Skills/tdd/mocking.md`
- `Skills/tdd/refactoring.md`
- `Skills/tdd/deep-modules.md`
- `Skills/tdd/interface-design.md`

How to apply in this workflow:
1. Write tests for observable behavior first.
2. Implement minimal code to pass.
3. Refactor only in green state.
4. Keep module interfaces small and deep.

## 6. Step-by-Step Implementation by Phase (SDD)

## 6.1 Phase 0 - Foundation
Goal:
- Establish toolchain, project scaffold, and package layout.

Actions:
1. Validate Xcode/Swift toolchain.
2. Install/use XcodeGen.
3. Create app scaffold and local packages.
4. Add baseline README and ignore rules.
5. Build and verify baseline.

Expected output:
- Compiling SwiftUI app skeleton
- Package graph ready for phased implementation

Xcode evidence:

![Phase 0 - Screen 01](XCode_Screen/XCode%20-%20Version%20-%20Phase%200%20-%2001.png)

![Phase 0 - Screen 02](XCode_Screen/XCode%20-%20Version%20-%20Phase%200%20-%2002.png)

## 6.2 Phase 1 - Domain + SRT Core
Goal:
- Implement subtitle domain model and SRT utilities first.

Actions:
1. Create domain entities (language, cue, document, timestamp).
2. Implement parsing/formatting logic for SRT.
3. Enforce line constraints in wrapping logic.
4. Write and run unit tests for all core rules.

Expected output:
- Stable domain core with strong test coverage

Xcode evidence:

![Phase 1 - Screen 01](XCode_Screen/XCode%20-%20Version%20-%20Phase%201%20-%2001.png)

![Phase 1 - Screen 02](XCode_Screen/XCode%20-%20Version%20-%20Phase%201%20-%2002.png)

## 6.3 Phase 2 - Import + Audio Extraction
Goal:
- Accept media files and produce whisper-ready WAV audio.

Actions:
1. Build import UI flow.
2. Validate media metadata and audio track availability.
3. Extract audio to 16kHz mono PCM WAV.
4. Add progress/cancellation behavior.
5. Add tests for extraction and format correctness.

Expected output:
- Reliable extraction pipeline into transcription input format

Xcode evidence:

![Phase 2 - Screen 01](XCode_Screen/XCode%20-%20Version%20-%20Phase%202%20-%2001.png)

## 6.4 Phase 3 - Transcription Pipeline
Goal:
- Integrate whisper workflow and present generated cues.

Actions:
1. Wire transcription engine.
2. Add source language selection + auto-detect path.
3. Stream cues as transcription progresses.
4. Apply subtitle line constraints to generated text.
5. Validate with build and tests.

Expected output:
- End-to-end transcription from imported media

Xcode evidence:

![Phase 3 - Screen 01](XCode_Screen/XCode%20-%20Version%20-%20Phase%203%20-%2001.png)

![Phase 3 - Screen 02](XCode_Screen/XCode%20-%20Version%20-%20Phase%203%20-%2002.png)

![Phase 3 - Screen 03](XCode_Screen/XCode%20-%20Version%20-%20Phase%203%20-%2003.png)

## 6.5 Phase 4 - Subtitle Editor
Goal:
- Support robust cue editing before translation.

Actions:
1. Add cue editing UI and operations.
2. Implement split/merge and timing edits.
3. Add undo/redo.
4. Add project serialization and reopen support.
5. Improve SRT export flow.

Expected output:
- Production-grade editing experience for original subtitles

Xcode evidence:

![Phase 4 - Screen 01](XCode_Screen/XCode%20-%20Version%20-%20Phase%204%20-%2001.png)

![Phase 4 - Screen 02](XCode_Screen/XCode%20-%20Version%20-%20Phase%204%20-%2002.png)

![Phase 4 - Screen 03](XCode_Screen/XCode%20-%20Version%20-%20Phase%204%20-%2003.png)

## 6.6 Phase 5 - MLX Translation Engine
Goal:
- Translate with sentence context, not cue-isolated text.

Actions:
1. Introduce translation package architecture.
2. Group cues into sentence-aware blocks.
3. Generate strict prompt format for translation.
4. Parse structured output safely.
5. Integrate MLX engine and model loading.
6. Add tests for grouping/prompting/parsing and translation orchestration.

Expected output:
- Reliable context-aware translation engine with fallback behavior

Xcode evidence:

![Phase 5 - Screen 01](XCode_Screen/XCode%20-%20Version%20-%20Phase%205%20-%2001.png)

## 6.7 Phase 6 - Translation UI + Dual Editing + Export Modes
Goal:
- Expose translation operations in UI and complete export matrix.

Actions:
1. Add translate flow and target language selection.
2. Add side-by-side original/translation editing.
3. Add per-cue translation regeneration.
4. Add export modes: original, translation, bilingual.
5. Add bilingual fallback to dual files when limits fail.

Expected output:
- Full bilingual workflow and flexible output generation

Xcode evidence:

![Phase 6 - Screen 01](XCode_Screen/XCode%20-%20Version%20-%20Phase%206%20-%2001.png)

## 6.8 Phase 7 - Polish and Hardening
Goal:
- Improve resilience, maintainability, and operator UX.

Actions:
1. Add settings and defaults.
2. Add model disk management.
3. Add memory-pressure unload behavior.
4. Add accessibility labels.
5. Improve project reopen and state continuity.

Expected output:
- Stable local-testing release candidate

## 7. Terminal Execution Evidence (Chronological)
Use this sequence as the execution timeline for the full SDD journey.

![Terminal 001](TerminalCLI/Claude%20CLI%20-%20001.png)
![Terminal 002](TerminalCLI/Claude%20CLI%20-%20002.png)
![Terminal 003](TerminalCLI/Claude%20CLI%20-%20003.png)
![Terminal 004](TerminalCLI/Claude%20CLI%20-%20004.png)
![Terminal 005](TerminalCLI/Claude%20CLI%20-%20005.png)
![Terminal 006](TerminalCLI/Claude%20CLI%20-%20006.png)
![Terminal 007](TerminalCLI/Claude%20CLI%20-%20007.png)
![Terminal 008](TerminalCLI/Claude%20CLI%20-%20008.png)
![Terminal 009](TerminalCLI/Claude%20CLI%20-%20009.png)
![Terminal 010](TerminalCLI/Claude%20CLI%20-%20010.png)
![Terminal 011](TerminalCLI/Claude%20CLI%20-%20011.png)
![Terminal 012](TerminalCLI/Claude%20CLI%20-%20012.png)
![Terminal 013](TerminalCLI/Claude%20CLI%20-%20013.png)
![Terminal 014](TerminalCLI/Claude%20CLI%20-%20014.png)
![Terminal 015](TerminalCLI/Claude%20CLI%20-%20015.png)
![Terminal 016](TerminalCLI/Claude%20CLI%20-%20016.png)
![Terminal 017](TerminalCLI/Claude%20CLI%20-%20017.png)
![Terminal 018](TerminalCLI/Claude%20CLI%20-%20018.png)
![Terminal 019](TerminalCLI/Claude%20CLI%20-%20019.png)
![Terminal 020](TerminalCLI/Claude%20CLI%20-%20020.png)
![Terminal 021](TerminalCLI/Claude%20CLI%20-%20021.png)
![Terminal 022](TerminalCLI/Claude%20CLI%20-%20022.png)
![Terminal 023](TerminalCLI/Claude%20CLI%20-%20023.png)
![Terminal 024](TerminalCLI/Claude%20CLI%20-%20024.png)
![Terminal 025](TerminalCLI/Claude%20CLI%20-%20025.png)
![Terminal 026](TerminalCLI/Claude%20CLI%20-%20026.png)

## 8. Reproducible Prompt Script (Suggested)
Use this order to reproduce the same SDD behavior:
1. Run `001` exactly to force plan-first mode.
2. Submit product brief (`002`).
3. Let Claude generate requirements/architecture/roadmap (`003`, `004`).
4. Answer open questions (`005`).
5. Ask to continue with explicit phase commands:
   - "start phase 0"
   - "start phase 1"
   - ...
   - "start phase 7"
6. At each phase, require:
   - tests passing
   - build passing
   - clear summary before moving to next phase
7. End with manual QA checklist and a v2 planning handoff (`015`).

## 9. Lessons Learned
1. SDD + prompt staging prevented premature implementation mistakes.
2. Locking decisions early reduced churn in later phases.
3. Context-aware translation required sentence-level grouping to preserve meaning.
4. TDD style paid off in confidence while changing subtitle and export logic.
5. Skills gave structure to both decision quality (`grill-with-docs`) and implementation quality (`tdd`).

## 10. Next Step (Version 2)
The artifact `ClaudeCLI/015-Prompt Version 2` starts the next planning cycle.
Use this Tutorial.md as the baseline and continue with a new SDD loop for v2 requirements.
