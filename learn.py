import asyncio


async def worker(name):
    print(f"{name} 开始")

    await asyncio.sleep(2)

    print(f"{name} 结束")


async def main():
    asyncio.create_task(worker("worker-1"))
    asyncio.create_task(worker("worker-2"))
    asyncio.create_task(worker("worker-3"))

    print("main 开始")

    await asyncio.sleep(0)

    print("main 结束")


asyncio.run(main())
