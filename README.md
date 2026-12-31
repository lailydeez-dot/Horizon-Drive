# Horizon Drive

The mobile and PC game source package is `Horizon-Drive-Source.zip`.

## Publish the game

1. Upload the original source ZIP to the root of the `main` branch, keeping the filename unchanged.
2. In [Settings → Pages](https://github.com/lailydeez-dot/Horizon-Drive/settings/pages), choose **GitHub Actions** as the build source.
3. In [Actions](https://github.com/lailydeez-dot/Horizon-Drive/actions), open **Horizon Drive mobile and web** and select **Run workflow** if the upload did not already trigger a run.

After a successful Pages deployment, open the website at the URL shown in the deployment summary. On iPhone, use Safari's Share → Add to Home Screen to install the web edition. The PC edition is available at `pc.html` within the deployed website.

## Native mobile builds

The workflow packages a debug-signed Android APK and an unsigned iOS IPA as downloadable build artifacts. The IPA requires valid Apple signing before it can be installed on a physical iPhone. These builds must be tested on actual devices.

The full game has not been uploaded until the source ZIP appears in this repository.
