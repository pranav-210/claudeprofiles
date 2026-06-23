# Claude Profiles — Role-Based Slash Commands

A set of expert role personas for use as custom slash commands in VS Code (Claude Code extension) or Claude Agent.

## Available Profiles

| Command | Role | Layer |
|---------|------|-------|
| `/pm` | Product Manager | Ideation & Product Definition |
| `/tpm` | Technical Product Manager | Ideation & Product Definition |
| `/ba` | Business Analyst | Ideation & Product Definition |
| `/architect` | Solution / System Architect | Architecture & Technical Design |
| `/techlead` | Engineering Lead / Tech Lead | Architecture & Technical Design |
| `/ux` | UX Designer | Experience & Interface Design |
| `/ui` | UI Designer / Design Engineer | Experience & Interface Design |
| `/engineer` | Senior Software Engineer | Core Engineering |
| `/specialized-engineer` | Specialized Engineer (Data/Security/Platform) | Core Engineering |
| `/qa` | QA Director — Multi-Persona QA Intelligence System | Quality & Testing |
| `/qa-classic` | QA Engineer / Tester (single persona, legacy) | Quality & Testing |
| `/sdet` | SDET | Quality & Testing |
| `/debugger` | Debugger | Core Engineering |

## Setup

Works with **Claude Code** (slash commands) and **Cursor** (agent skills). All profiles install the same way — copy files to the right folder. The `/qa` command also needs the `qa/personas/` folder (or Cursor skill equivalent).

### Claude Code

#### Project-level (recommended)

```bash
mkdir -p .claude/commands
cp claudeprofiles/*.md .claude/commands/
cp -r claudeprofiles/qa .claude/qa
```

```powershell
# Windows
mkdir .claude\commands 2>$null
copy claudeprofiles\*.md .claude\commands\
xcopy claudeprofiles\qa .claude\qa /E /I
```

#### Global

```bash
# macOS/Linux
cp claudeprofiles/*.md ~/.claude/commands/
cp -r claudeprofiles/qa ~/.claude/qa
```

```powershell
# Windows
copy claudeprofiles\*.md %USERPROFILE%\.claude\commands\
xcopy claudeprofiles\qa %USERPROFILE%\.claude\qa /E /I
```

Each `.md` file becomes a `/command-name` in Claude Code. Restart your chat session after copying.

### Cursor

Cursor uses **skills** instead of flat command files. The repo ships ready-to-copy skill definitions under `cursor/`.

#### Project-level

```bash
mkdir -p .cursor/skills/qa/personas .cursor/skills/qa-classic
cp claudeprofiles/cursor/qa/SKILL.md .cursor/skills/qa/
cp claudeprofiles/cursor/qa-classic/SKILL.md .cursor/skills/qa-classic/
cp claudeprofiles/qa/personas/* .cursor/skills/qa/personas/
```

```powershell
# Windows
mkdir .cursor\skills\qa\personas 2>$null
mkdir .cursor\skills\qa-classic 2>$null
copy claudeprofiles\cursor\qa\SKILL.md .cursor\skills\qa\
copy claudeprofiles\cursor\qa-classic\SKILL.md .cursor\skills\qa-classic\
copy claudeprofiles\qa\personas\* .cursor\skills\qa\personas\
```

#### Global

```bash
# macOS/Linux
mkdir -p ~/.cursor/skills/qa/personas ~/.cursor/skills/qa-classic
cp claudeprofiles/cursor/qa/SKILL.md ~/.cursor/skills/qa/
cp claudeprofiles/cursor/qa-classic/SKILL.md ~/.cursor/skills/qa-classic/
cp claudeprofiles/qa/personas/* ~/.cursor/skills/qa/personas/
```

```powershell
# Windows
mkdir %USERPROFILE%\.cursor\skills\qa\personas 2>nul
mkdir %USERPROFILE%\.cursor\skills\qa-classic 2>nul
copy claudeprofiles\cursor\qa\SKILL.md %USERPROFILE%\.cursor\skills\qa\
copy claudeprofiles\cursor\qa-classic\SKILL.md %USERPROFILE%\.cursor\skills\qa-classic\
copy claudeprofiles\qa\personas\* %USERPROFILE%\.cursor\skills\qa\personas\
```

Type `/qa` or `/qa-classic` in the Cursor chat slash menu. Restart your chat session after copying.

### Install script (optional — installs everything at once)

If you prefer not to copy manually, run the install script from the `claudeprofiles` directory:

```powershell
# Windows
.\install.ps1              # global + project
.\install.ps1 -Scope Global
.\install.ps1 -Scope Project
```

```bash
# macOS/Linux
chmod +x install.sh
./install.sh               # global + project
./install.sh global
./install.sh project
```

The script installs all profiles to Claude Code and both QA skills to Cursor.

## Usage

```
/pm Define a feature for onboarding new users with social login

/architect Design the backend service for a real-time notification system

/qa Test this new employee import feature

/qa-classic Write test cases for the checkout flow including payment failure scenarios

/engineer Review the following authentication middleware for security and correctness
```

You can also invoke them with selected code in your editor — files that include `$SELECTION` will automatically include your highlighted code.

## Dynamic Placeholders

- `$ARGUMENTS` — text you type after the command name
- `$SELECTION` — code or text selected in your editor at time of invocation

## File Structure

```
claudeprofiles/
├── README.md
├── install.ps1            # Optional: one-step install (Windows)
├── install.sh             # Optional: one-step install (macOS/Linux)
├── pm.md
├── tpm.md
├── ba.md
├── architect.md
├── techlead.md
├── ux.md
├── ui.md
├── engineer.md
├── specialized-engineer.md
├── debugger.md
├── qa.md                  # QA Director (orchestrates 12 personas)
├── qa-classic.md          # Original single-persona QA (backward compatible)
├── qa/
│   └── personas/          # 12 QA persona prompts (required for /qa)
├── cursor/
│   ├── qa/SKILL.md        # Cursor-ready /qa skill
│   └── qa-classic/SKILL.md
└── sdet.md
```

## Multi-Persona QA (`/qa`)

The enhanced `/qa` command runs a **QA Director** that simulates a full QA team by dispatching 12 specialized personas in parallel:

```
QA Director
    ├── Requirement Compliance QA
    ├── Exploratory User Behavior QA
    ├── Integration Impact QA
    ├── Regression Hunter QA
    ├── Security Abuse QA
    ├── Performance & Scalability QA
    ├── Data Integrity QA
    ├── UX Frustration QA
    ├── Accessibility QA
    ├── Compatibility QA
    ├── Chaos QA
    └── Domain Expert QA
```

Each persona thinks independently, returns structured JSON findings, and the Director consolidates them into a single **QA Execution Report** with prioritized defects, test cases, regression recommendations, and release confidence.

Use `/qa-classic` when you want the original single QA Engineer persona without team orchestration.
