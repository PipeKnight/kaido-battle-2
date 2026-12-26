Draft. This version is not released.

### Changed since 0.1.2

- On SteamOS and other Linux systems without build tools the setup downloads them itself.
- If a setup fails, the newest file in the folder `logs` says why.
- If the setup is ended early, for example by a launcher, the parts it started end with it. Before, the game could go on preparing itself unseen.
- If Windows refuses a disc image, the message names the disc that was found.
