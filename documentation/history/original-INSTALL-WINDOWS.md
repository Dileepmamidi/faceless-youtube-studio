# Windows installation

1. Run `scripts\\setup-skill.ps1` and type `YES` to copy the skill to `%USERPROFILE%\\.claude\\skills\\faceless-youtube-studio\\`.
2. Restart Claude Code and invoke `/faceless-youtube-studio`.
3. Run `Set-ExecutionPolicy -Scope Process Bypass; .\\scripts\\preflight.ps1`.
4. Recommended HyperFrames install, only after approval and checking current upstream docs:
   ```powershell
   claude plugin marketplace add heygen-com/hyperframes
   claude plugin install hyperframes@hyperframes
   ```
5. Verify with `claude plugin details hyperframes` and `npx hyperframes --help`.
6. Review `config\\repositories.json`; do not install all optional repos. Check current README, dependencies, maintenance and licence; ask approval and record versions.
7. Copy `config\\.env.example` to `.env` and add only approved API keys. Never commit `.env`.

HyperFrames renders motion graphics; it does not provide stock footage. Ask before media downloads and AI use. No background music by default.
