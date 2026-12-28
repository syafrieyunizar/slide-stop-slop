"""Exercise the actual MCP HTTP transport on a temporary loopback port."""
import asyncio, json, socket
from unittest.mock import patch
import httpx, uvicorn
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
import server

async def run():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}{server.PATH}"
        http = uvicorn.Server(uvicorn.Config(server.app,log_level="error"))
        with patch.object(server,"sync",side_effect=OSError("simulated offline")):
            task = asyncio.create_task(http.serve(sockets=[sock]))
            try:
                while not http.started:
                    if task.done():
                        await task
                        raise RuntimeError("server startup failed")
                    await asyncio.sleep(.05)
                async with streamable_http_client(url) as (rx,tx,_):
                    async with ClientSession(rx,tx) as session:
                        await session.initialize()
                        names={x.name for x in (await session.list_tools()).tools}
                        assert names=={"list_catalog","get_preview","get_template","get_manifest","get_skill"}
                        async def call(name,**kw):
                            r=await session.call_tool(name,kw)
                            assert not r.isError, r.content[0].text
                            return json.loads(r.content[0].text)
                        cat=await call("list_catalog")
                        v=cat["version"]
                        print("HTTP MCP",v,names,flush=True)
                        assert len(cat["templates"])>=11
                        assert (await call("list_catalog",category="MED",query="disease"))["templates"][0]["code"]=="MED"
                        n=0
                        for t in cat["templates"]:
                            args=dict(code=t["code"],version=v)
                            p=await call("get_preview",**args)
                            n+=len(p["previews"])
                            assert len(p["previews"])==t["previews"]
                            f=await call("get_template",**args)
                            assert bool(f["download_url"])==t["available"]
                            if t["available"]:
                                assert v in f["download_url"]
                            m=await call("get_manifest",**args)
                            assert m["count"]==len(m["slides"])
                        assert n>=47
                        img=await session.call_tool("get_preview",dict(code="med",inline=True,number=1))
                        assert img.content[1].data.startswith("iVBOR")
                        assert (await call("get_manifest",code="MED",mode="layout",index=1))["slide"]["slots"]
                        assert v in (await call("get_manifest",code="MED",mode="full"))["url"]
                        for section in server.SECTIONS:
                            assert (await call("get_skill",section=section))["instructions"]
                        for name,kw in [("get_template",dict(code="../")),("list_catalog",dict(version="../../")),("get_manifest",dict(code="MED",mode="layout",index=999)),("get_skill",dict(section="shell")),("get_preview",dict(code="MED",number=999))]:
                            assert (await session.call_tool(name,kw)).isError
                        print("PASS",len(cat["templates"]),"entries",n,"previews, inline PNG, manifests, 8 sections, invalid inputs, offline cache")
                async with httpx.AsyncClient(trust_env=False) as client:
                    assert (await client.post(url,json={"jsonrpc":"2.0","id":2,"method":"tools/list"},headers={"Origin":"https://invalid.example"})).status_code==403
                    server.requests.extend([server.time.monotonic()]*120)
                    assert (await client.post(url)).status_code==429
                    print("PASS origin + rate limit")
            finally:
                http.should_exit=True
                await task

if __name__=="__main__":
    asyncio.run(run())

