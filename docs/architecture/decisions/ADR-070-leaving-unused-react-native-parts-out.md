# ADR-070: Leaving unused React Native parts out of the phone app, and compressing its wording

- **Status:** Accepted (2026-12-28)
- **Date:** 2026-12-28

## Context
The Android bundle may be 2,300,000 B and stood at 2,289,488 B, with several phone screens still to come. The limit was not to be raised, and no
feature, language, accessibility label or test was to be removed. Two things in the bundle did nothing for the reader: parts of React Native that no
code asks for (Metro cannot tell and keeps them), and Hindi and Marathi wording stored at one to two bytes a character.

## Decision
1. **A Babel step removes the getters of React Native parts that nothing uses** (`apps/mobile/scripts/leave-out-parts.js`). The list names each part. No
   file in `node_modules` is changed; the step works on what Metro reads during a build.
2. **Asking for a part that is left out stops the build and names it.** The step checks every import, `require` and re-export of the project and of its
   libraries, and also stops when it cannot tell what a file uses. It stops too when React Native no longer offers a listed part.
3. **A development build keeps every part,** but the project's own code is checked there as well. The browser build is not touched.
4. **A Babel step compresses the Hindi and Marathi wording** (`apps/mobile/scripts/pack-translations.js`), and the app unpacks it at the first text shown
   in either language. The sources stay plain and readable. The format is DEFLATE from Node's own `zlib`, so there is no new dependency.

## Alternatives
- **Expo's tree shaking.** It saved 106,504 B on the old source and needs no list, but Expo marks it unstable, it changes every module, and it cannot be
  tried on a phone here.
- **A language as an asset file.** Reading an asset is asynchronous, so the first screen could appear in English. It would only move the bytes.
- **A generated, committed file of compressed wording.** Every branch that adds a text would conflict in it.
- **Replacing Expo's web streams (68 KB).** The live progress view reads its answer through them.
- **Patching React Native in `node_modules`.** A patch breaks at each upgrade and is harder to see than a list.

## Consequences
- Since 2026-12-31 the list also covers `expo-file-system`: its 16 old functions that only throw.
- Using `FlatList` later means deleting two names from the list, and costs 50,724 B.
- Upgrading React Native can stop the build with a request to update the list.
- The first Hindi or Marathi text waits for the unpacking: about 21 ms in Node without its compiler on a desktop. It was never measured on a phone.
- Metro does not notice changes to the two scripts. Start it once with `--clear` after one.
- Sizes, and what was and was not checked: `docs/development/performance-budgets.md`, mobile section.
