#bhaptics_test.py 
#
#https://github.com/Ofisare/VRCompanion/tree/main
#
# duration should be place before intensity or the script will fail. 
#
# duration or intesity can be used alone, or you can remove both.
# 
# Do not use .tact, just ue the name of the .tact pattern
#####--------------


# Custom .tact pattern placed in a subfolder in the  'scritpts\haptica' dorecrtory.

circleKey = hapticPlayer.registerFromScripts(
    "test/vest/Circle",
    duration=1.8,
    intensity=0.2
)

gestureTracker.triggerRight.enabled = True
gestureTracker.triggerRight.action = Action()
gestureTracker.triggerRight.haptics.hold = circleKey


# Default .tact pattern hardcoded in vr_companion.py. See README.md found in user_scripts for available haptics

hapticPlayer.registerFromScripts(
    "Holster Left",
    duration=1.8,
    intensity=0.6
)

gestureTracker.triggerLeft.enabled = True
gestureTracker.triggerLeft.action = Action()
gestureTracker.triggerLeft.haptics.hold = "Holster Left"