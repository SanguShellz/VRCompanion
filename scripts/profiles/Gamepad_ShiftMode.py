#https://github.com/Ofisare/VRCompanion/releases

#https://github.com/Ofisare/FreePIE

vr.configureInput(OpenXR_All) 

# Updated Gamepad_ShiftMode.py with ShiftGrip + L3 toggle behavior (with adjustable timing)

vrToGamepad.setController(VigemController.XBoxController)

# --- Default setup ---
vrToGamepad.leftTriggerMode.current = 1
vrToGamepad.rightTriggerMode.current = 2

vrToGamepad.leftStickMode.current = 1   # left analog active by default
vrToGamepad.rightStickMode.current = 2
vrToGamepad.dpadMode.current = 0        # D-pad off by default

# --- Mode tracking ---
gripShiftMode = Mode()   # "Active" when left grip (GripShift) is held
rightGripMode = Mode()   # "Held" when right grip is held
waitMode = Mode()        # "Waiting" when GripShift was released while rightGrip still held
leftStickToggleMode = Mode()  # Tracks whether analog or D-pad is active

# --- Optional tuning ---
# Adjust the threshold between tap and hold for L3 toggle behavior (in seconds)
L3_TAP_HOLD_THRESHOLD = 0.25

# --- Right Grip ---
gestureTracker.gripRight.enabled = True
gestureTracker.gripRight.action = MultiAction([
    ModeSwitchWithReset(rightGripMode, "Held", None),
    ActionSplit([
        MultiAction([
            ModeBasedAction(
                gripShiftMode,
                {"Active": GamepadSetState(VigemButton.ShoulderLeft, True)},
                GamepadSetState(VigemButton.ShoulderRight, True)
            )
        ]),
        MultiAction([
            GamepadSetState(VigemButton.ShoulderLeft, False),
            GamepadSetState(VigemButton.ShoulderRight, False),
            ModeSwitch(waitMode, 0)
        ])
    ])
])

# --- Left Grip (GripShift) ---
gestureTracker.gripLeft.enabled = True
gestureTracker.gripLeft.action = MultiAction([
    ModeSwitchWithReset(gripShiftMode, "Active", None),
    ActionSplit([
        MultiAction([
            ModeSwitch(vrToGamepad.dpadMode, 1),
            ModeSwitch(vrToGamepad.leftStickMode, 0),
            ModeBasedAction(
                waitMode,
                {
                    "Waiting": ModeBasedAction(
                        rightGripMode,
                        {
                            "Held": MultiAction([
                                GamepadSetState(VigemButton.ShoulderLeft, True),
                                GamepadSetState(VigemButton.ShoulderRight, True),
                                ModeSwitch(waitMode, 0)
                            ])
                        },
                        MultiAction([
                            ModeSwitch(waitMode, 0),
                            Action()
                        ])
                    )
                },
                ModeBasedAction(
                    rightGripMode,
                    {"Held": GamepadSetState(VigemButton.ShoulderLeft, True)},
                    Action()
                )
            )
        ]),
        MultiAction([
            ModeSwitch(vrToGamepad.dpadMode, 0),
            ModeSwitch(vrToGamepad.leftStickMode, 1),
            ModeBasedAction(
                rightGripMode,
                {
                    "Held": MultiAction([
                        GamepadSetState(VigemButton.ShoulderLeft, False),
                        GamepadSetState(VigemButton.ShoulderRight, True),
                        ModeSwitch(waitMode, "Waiting")
                    ])
                },
                GamepadSetState(VigemButton.ShoulderLeft, False)
            )
        ])
    ])
])

# --- Left Stick Button (L3) ---
gestureTracker.buttonLeftStick.enabled = True
gestureTracker.buttonLeftStick.action = ModeBasedAction(
    gripShiftMode,
    {
        # When GripShift held
        "Active": TimeBased([
            # Tap: toggle between D-pad and analog
            ModeBasedAction(
                leftStickToggleMode,
                {
                    "Dpad": MultiAction([
                        ModeSwitch(leftStickToggleMode, "Analog"),
                        ModeSwitch(vrToGamepad.dpadMode, 0),
                        ModeSwitch(vrToGamepad.leftStickMode, 1)
                    ]),
                    "Analog": MultiAction([
                        ModeSwitch(leftStickToggleMode, "Dpad"),
                        ModeSwitch(vrToGamepad.dpadMode, 1),
                        ModeSwitch(vrToGamepad.leftStickMode, 0)
                    ])
                },
                MultiAction([
                    ModeSwitch(leftStickToggleMode, "Dpad"),
                    ModeSwitch(vrToGamepad.dpadMode, 1),
                    ModeSwitch(vrToGamepad.leftStickMode, 0)
                ])
            ),
            # Hold: normal L3 press
            GamepadPress(VigemButton.ThumbLeft)
        ], L3_TAP_HOLD_THRESHOLD)  # configurable threshold between tap and hold
    },
    # Default (GripShift not active): normal behavior
    GamepadPress(VigemButton.ThumbLeft)
)

# --- Right Stick Button (R3) ---
gestureTracker.buttonRightStick.enabled = True
gestureTracker.buttonRightStick.action = GamepadPress(VigemButton.ThumbRight)

# --- Face buttons ---
gestureTracker.buttonA.enabled = True
gestureTracker.buttonA.action = GamepadPress(VigemButton.A)
gestureTracker.buttonB.enabled = True
gestureTracker.buttonB.action = GamepadPress(VigemButton.B)
gestureTracker.buttonX.enabled = True
gestureTracker.buttonX.action = GamepadPress(VigemButton.X)
gestureTracker.buttonY.enabled = True
gestureTracker.buttonY.action = GamepadPress(VigemButton.Y)
