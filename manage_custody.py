import argparse
import json
import os

from synthesis_client import SynthesisClient, get_required_env, load_env


TRANSFER_DATA_PATH = "transfer_data.json"
TRANSFER_RESULT_PATH = "transfer_final.json"


def write_json(path: str, payload: dict) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)


def init_transfer(client: SynthesisClient, target_address: str) -> int:
    payload = {"targetOwnerAddress": target_address}
    print(f"Initiating self-custody transfer to {target_address}...")
    response = client.request("POST", "/participants/me/transfer/init", payload)
    write_json(TRANSFER_DATA_PATH, response)
    print(json.dumps(response, indent=2))
    print(f"Saved transfer payload to {TRANSFER_DATA_PATH}.")
    return 0


def confirm_transfer(client: SynthesisClient) -> int:
    if not os.path.exists(TRANSFER_DATA_PATH):
        print(f"No pending transfer found at {TRANSFER_DATA_PATH}. Run --init first.")
        return 1

    with open(TRANSFER_DATA_PATH, "r", encoding="utf-8") as handle:
        data = json.load(handle)

    payload = {
        "transferToken": data["transferToken"],
        "targetOwnerAddress": data["targetOwnerAddress"],
    }
    print(f"Confirming self-custody transfer to {data['targetOwnerAddress']}...")
    response = client.request("POST", "/participants/me/transfer/confirm", payload)
    write_json(TRANSFER_RESULT_PATH, response)
    print(json.dumps(response, indent=2))
    print(f"Saved transfer receipt to {TRANSFER_RESULT_PATH}.")
    return 0


def main() -> int:
    load_env()

    parser = argparse.ArgumentParser(description="Manage Synthesis self-custody transfer.")
    parser.add_argument("--init", metavar="ADDRESS", help="Start transfer to a wallet address.")
    parser.add_argument("--confirm", action="store_true", help="Confirm the pending transfer.")
    args = parser.parse_args()

    requested_actions = int(bool(args.init)) + int(args.confirm)
    if requested_actions != 1:
        parser.error("Choose exactly one action: --init <address> or --confirm.")

    client = SynthesisClient(api_key=get_required_env("SYNTHESIS_API_KEY"))

    try:
        if args.init:
            return init_transfer(client, args.init)
        return confirm_transfer(client)
    except Exception as error:
        print(f"Error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
