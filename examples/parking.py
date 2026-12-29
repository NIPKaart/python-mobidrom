"""Read the three reference resources and show their source timestamps."""

import asyncio

from mobidrom import MOBIDROM, ParkingFeed


async def main() -> None:
    """Show the source publication and first site in each response."""
    async with MOBIDROM() as client:
        for feed in (
            ParkingFeed.PARKING_DUESSELDORF,
            ParkingFeed.PR_VRR,
            ParkingFeed.DISABLED_BIELEFELD,
        ):
            publication = await client.parking_collection(feed)
            print(feed.name, publication.received_count, publication.publication_time)
            site = publication.sites[0]
            print(site.id, site.name, site.last_update, site.available_spaces)


if __name__ == "__main__":
    asyncio.run(main())
