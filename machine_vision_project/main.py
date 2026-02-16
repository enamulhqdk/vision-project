import argparse
from perception.detect_color import detect_objects
from robot.robot_control import pick_and_place


def run_detect(mode):
    """
    Run detection and optionally execute robot movement
    """

    results = detect_objects(show_windows=True)

    if len(results) == 0:
        print("\n❌ No targets found")
        return

    print(f"\n✅ {len(results)} targets found\n")

    for i, obj in enumerate(results):
        px = obj["pixel"]
        rb = obj["robot"]

        print(f"Target {i+1}")
        print(f"  Pixel (u,v): {px}")
        print(f"  Robot (X,Y): ({rb[0]:.2f}, {rb[1]:.2f})\n")

    # ============================
    # EXECUTION MODE
    # ============================

    if mode == "execute":

        confirm = input(
            "\n⚠ Execute mode selected. Robot WILL MOVE.\n"
            "Continue? (y/n): "
        )

        if confirm.lower() == "y":

            # Take first detected object
            first_target = results[0]["robot"]

            print(f"\n🚀 Sending robot to: {first_target}")
            pick_and_place(first_target)

        else:
            print("Execution cancelled.")

    else:
        print("🟢 Plan mode (robot will NOT move)")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "command",
        choices=["detect"],
        help="Command to run"
    )

    parser.add_argument(
        "--mode",
        choices=["plan", "execute"],
        default="plan",
        help="Operating mode"
    )

    args = parser.parse_args()

    if args.command == "detect":
        run_detect(args.mode)
