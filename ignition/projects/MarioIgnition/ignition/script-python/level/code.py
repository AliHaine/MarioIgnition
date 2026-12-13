def load():
    response = system.net.httpClient.get(
        "http://127.0.0.1:8088/system/webdev/MarioIgnition/levels/world_1_1.json",
        timeout=5000
    )

    if response.statusCode != 200:
        raise ValueError("HTTP %s" % response.statusCode)

    return system.tag.writeBlocking(
        ["[default]world/Collisions"],
        [response.json]
    )[0]