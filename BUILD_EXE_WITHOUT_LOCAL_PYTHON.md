# Build the Windows EXE without installing Python on your PC

This project includes a GitHub Actions workflow that builds the Windows executable on a hosted Windows runner. Python is installed only on that remote build machine; your own PC does not need Python to run the resulting EXE.

## Steps

1. Sign in to GitHub or create a free account at https://github.com/.
2. Create a new repository. You can name it `robrun-pro-standalone`.
3. Upload the contents of this project ZIP into the repository, keeping the `.github/workflows/build-windows.yml` folder structure intact.
4. Open the repository's **Actions** tab.
5. Select **Build RobRun Pro Windows EXE** in the left sidebar.
6. Click **Run workflow**, then click the green **Run workflow** button.
7. Wait for the workflow to finish successfully.
8. Open the completed workflow run. At the bottom, under **Artifacts**, download `RobRunProStandalone-Windows`.
9. Extract the downloaded artifact ZIP and double-click `RobRunProStandalone.exe`.

The resulting EXE is a one-file Windows build and does not require Python to be installed on the computer that runs it. Windows SmartScreen may show an unfamiliar-app warning because this prototype is not code-signed; only run software you built from or trust in this project.

## Scope

This remains a standalone interface demo with synthetic sample data. It does not connect to RobRun, inspect or modify game memory, inject into the game, automate gameplay, or bypass anti-cheat.
