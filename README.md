# 🏰 Code of Meridaeia

A **single-player 3D coding RPG** that runs in the browser. Answer coding questions to make your hero strike; get them wrong and the monster strikes back.

![Battle screen](docs/screenshots/03-battle-start.png)

## What you play

- **Five heroes, five subjects:** Grom (Java), Malloc (C++), Ser Handshake (Networking), Artemis (Data Engineering) and Vulkun (Kernel Dev), plus Marakathalessa's own story once the others are done.
- **100+ questions** across three chapters per hero, from easy recall to tricky code tracing, each with an explanation.
- **A final boss**, Marakathalessa, where you type the answers yourself. Hints help, but each one lowers your damage.
- **Progression:** XP and levels, gold, loot drops, an armory of weapons, armor and items, and a skill tree.
- **Phones and desktops:** touch-friendly layout, keyboard shortcuts, and a low-graphics mode for slow devices. Progress saves in the browser, so there is no sign-up.

## Built with

React 19, Three.js through React Three Fiber, Zustand for game state, TypeScript and Vite. Heroes, monsters and arenas are mostly built and animated in code; Grom uses a rigged `.glb` model (see `public/assets/models/CREDITS.md`).

## Run it

```bash
npm install
npm run dev
```

## Check it

```bash
npm test          # game rules (Vitest)
npm run build     # type check and production build
npm run smoke     # plays the real game in a headless browser (needs Playwright)
```

`npm run smoke` saves screenshots to `tests/smoke/evidence/`, which is not committed.

## Deploy on Vercel

Import this repository in Vercel. `vercel.json` already sets the build command (`npm run build`) and output folder (`dist`). No environment variables are needed.

## Where things live

| Folder | What it holds |
|---|---|
| `src/data/` | Questions, shop, skills, lore, stories, and all balance numbers (`BALANCE` in `index.ts`) |
| `src/game/` | Rules (`logic.ts`), game state and saving (`store.ts`), sound (`audio.ts`) |
| `src/three/` | 3D heroes, monsters, arenas, animation and battle choreography |
| `src/ui/` | Menus, battle panel, shop, skills, codex, settings |
| `public/assets/` | Hero portraits, monster art, music and 3D models |
| `tests/` | Unit tests (`unit/`) and the browser smoke test (`smoke/`) |
| `tools/` | Helper scripts, such as exporting game data for the Godot version |
| `handoff/` | Brief and exported JSON data for a future Godot build |
| `docs/` | Design notes, future plans, concept art and screenshots |
| `.claude/agents/` | Claude Code helper roles for questions, balance, lore and playtesting |

The original 2D version of the game (plain JavaScript with a Supabase leaderboard) was removed from the repository on Dec 30 2026. It is still in the git history before that date.

## License

**MIT License** for the code, **CC BY-NC 4.0** for the game content and lore.
