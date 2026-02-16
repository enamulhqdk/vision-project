from .dobot_controller import (
    ConnectRobot,
    StartFeedbackThread,
    SetupRobot,
    MoveJ,
    MoveL,
    WaitArrive,
    ControlDigitalOutput,
    DisconnectRobot
)

from time import sleep


ROBOT_IP = "192.168.1.6"


def pick_and_place(target_xy):
    """
    Execute pick and place for a single target
    target_xy: (X, Y)
    """

    X, Y = target_xy

    # Adjust these for your setup
    SAFE_Z = 0
    PICK_Z = -30
    R = 0

    PLACE_POINT = [300, 40, -30, 30]  # Adjust to your box location

    try:
        print("\n=== CONNECTING TO ROBOT ===")
        dashboard, move, feed = ConnectRobot(ip=ROBOT_IP, timeout_s=5.0)
        feed_thread = StartFeedbackThread(feed)
        SetupRobot(dashboard, speed_ratio=40, acc_ratio=40)

        print("\n--- Moving above target ---")
        MoveL(move, [X, Y, SAFE_Z, R])
        WaitArrive([X, Y, SAFE_Z, R], tolerance=1.0)

        print("--- Moving down to pick ---")
        MoveL(move, [X, Y, PICK_Z, R])
        WaitArrive([X, Y, PICK_Z, R], tolerance=1.0)

        print("--- Activating gripper ---")
        ControlDigitalOutput(dashboard, output_index=1, status=1)
        sleep(0.3)

        print("--- Lifting object ---")
        MoveL(move, [X, Y, SAFE_Z, R])
        WaitArrive([X, Y, SAFE_Z, R], tolerance=1.0)

        print("--- Moving to place location ---")
        MoveJ(move, PLACE_POINT)
        WaitArrive(PLACE_POINT, tolerance=1.0)

        print("--- Releasing object ---")
        ControlDigitalOutput(dashboard, output_index=1, status=0)
        sleep(0.3)

        print("\n✅ Pick and place complete")

        DisconnectRobot(dashboard, move, feed, feed_thread)

    except Exception as e:
        print(f"❌ Robot error: {e}")
