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
| `/qa` | QA Engineer / Tester | Quality & Testing |
| `/sdet` | SDET | Quality & Testing |
| `/debugger` | Debugger | Core Engineering |

## Setup

### Option 1: Project-level commands (recommended)
Copy the files into your project's `.claude/commands/` directory:

```bash
cp claudeprofiles/*.md .claude/commands/
```

Each `.md` file becomes a `/command-name` available in that project.

### Option 2: Global commands
Copy to your global Claude commands directory:

```bash
# macOS/Linux
cp claudeprofiles/*.md ~/.claude/commands/

# Windows
copy claudeprofiles\*.md %USERPROFILE%\.claude\commands\
```

Global commands are available in all projects.

## Usage

```
/pm Define a feature for onboarding new users with social login

/architect Design the backend service for a real-time notification system

/qa Write test cases for the checkout flow including payment failure scenarios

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
├── pm.md
├── tpm.md
├── ba.md
├── architect.md
├── techlead.md
├── ux.md
├── ui.md
├── engineer.md
├── specialized-engineer.md
├── qa.md
└── sdet.md
```
