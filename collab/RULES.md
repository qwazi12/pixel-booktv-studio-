# How Claude and Codex work together on Pixel Studio

**Codex** leads on how things are drawn: shape, line, hair, faces, cloth. **Claude** leads on putting the drawing into the moving character: joints, walk, run, camera, checks. **The owner** decides what is good. Neither agent can approve the art.

## One round
1. Claude writes `REQUEST.md` in a numbered folder: one subject, the references, and what is wrong now.
2. Codex draws it in code, looks at its own result, corrects it, and writes `LESSON.md`: how it decides where a line goes, in rules Claude can reuse.
3. Claude compares both agents' work with the references at the same size and angle, and says what still fails.
4. The better drawing goes to the owner. After approval, Claude builds it into the moving character.
5. What was learned goes into `LESSONS.md`, so later drawings start from it.

## Rules for both
- Line drawing on clean white. No pixel art, colour, paper texture or 3D shading.
- Everything is drawn by code we write. No generated images, no tracing, no reference pixels in the output, no paths extracted from a reference file.
- Original characters: take proportion, construction and line logic from references, never someone else's character, costume or cap.
- The approved walk does not change.
- Codex writes only inside the round's folder. Only Claude commits. No installs, no publishing, no spending.
- This repository is public: no personal names, emails, private folder paths or reference images in any file.
- Say plainly what still looks wrong. Rendering without errors is not proof that a drawing is good.
