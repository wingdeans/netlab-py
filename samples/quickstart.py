from pprint import pprint

from netlab.sync_client import SyncClient


async def main():
    client = SyncClient()
    pprint(client.system_status_get())


if __name__ == "__main__":
    main()
