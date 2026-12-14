## Features Introduced in haptic_player.py

- Subfolder support for `.tact` files  
  Example:
  `test/vest/Circle.tact`

- Simplified path handling using `os.path.join`

- Relative `.tact` loading from:
  `scripts/haptics/`

- Pre-check for `.tact` file existence before registration

- Safe handling of missing files (returns `None` instead of continuing)

- Intensity field added to `Haptics` state

- Intensity passed through the registration pipeline

- WebSocket-safe registration keys for nested folders  
  Example:
  `test/vest/Circle` ? `test_vest_Circle`

- Added error handling (`try/except`) around WebSocket send operations

- Prevents invalid playback calls by checking key existence in `registeredProjectTimings`

- Defensive early exits in:
  - `submit_registered`
  - `submit_registered_with_option`

- Centralized `.tact` path resolution through helper function

- More consistent JSON send pipeline across submit functions

- Improved failure logging for:
  - register
  - send
  - advanced submit
  - frame submit

- Cleaner console output with reduced startup spam

- Safer nested-folder support for novice profile authors

- Profile scripts can now organize haptics into categories/subfolders without changing playback logic