# GIMA Stickman Automation

This starter project creates a 15-second vertical stickman animation and runs twice daily using GitHub Actions.

## Files

- `main.py` — generates `stickman_short.mp4`
- `requirements.txt` — Python dependencies
- `.github/workflows/daily.yml` — scheduled generation workflow

## Schedule

The workflow runs at 09:00 and 15:00 Sri Lanka time (UTC+5:30), plus it can be started manually from the Actions tab.

## Important

This starter version **generates a video and saves it as a GitHub Actions artifact**. It does not upload to YouTube yet. YouTube upload requires configuring a Google Cloud project, enabling YouTube Data API v3, OAuth consent, and securely adding credentials as GitHub Secrets. Do not put API keys, passwords, or OAuth tokens in these files or in a public repository.

## Run manually

Open the repository's **Actions** tab, select **GIMA Stickman Automation**, choose **Run workflow**, and start it. After the run finishes, download the `stickman-video-*` artifact.
