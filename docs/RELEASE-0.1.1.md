Draft. This version is not released.

### Changed since 0.1.0

- Signs, trees and the running digits of the time no longer show double while driving.
- Thin lines, gauge marks, dial numbers and other small lettering are complete in the window instead of frayed.

The game draws every second picture half a line higher. 0.1.0 mixed both pictures at the same height and everywhere, also where things move.
The patches come from my Battle Gear 3 and Wangan Midnight ports.

### Known limits

- At the very first start the window can stay black for some seconds while the graphics driver prepares itself. Later starts are quick.
- Fast running digits have only half their lines in each picture, and dial numbers can miss a line for moments.
