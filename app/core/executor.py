import docker
import asyncio
import tempfile
import os
import shutil
from app.core.ws_manager import manager
from app.core.session_store import store

client = docker.from_env()

TIMEOUT_SECONDS = 30

async def execute_script(session_id: str, script: str):
    await manager.broadcast_status(session_id, "running")

    # Create a temp dir to hold the user script
    tmpdir = tempfile.mkdtemp()

    try:
        # Write user script to temp dir
        script_path = os.path.join(tmpdir, "script.py")
        with open(script_path, "w") as f:
            f.write(script)

        # Run container
        container = client.containers.run(
            image="virtunode-sandbox",
            command="python3 /sandbox/script.py",
            volumes={
                tmpdir: {"bind": "/sandbox/usercode", "mode": "ro"},
                script_path: {"bind": "/sandbox/script.py", "mode": "ro"},
            },
            environment={
                "SESSION_ID": session_id,
                "VIRTUNODE_BASE": "http://172.17.0.1:8000"
            },
            mem_limit="128m",
            cpu_period=100000,
            cpu_quota=50000,
            network_mode="bridge",
            detach=True,
            remove=False
        )

        # Stream logs with timeout
        loop = asyncio.get_event_loop()

        async def stream_logs():
            for log in container.logs(stream=True, follow=True):
                line = log.decode("utf-8").strip()
                if line:
                    await manager.broadcast_output(session_id, line)

        try:
            await asyncio.wait_for(stream_logs(), timeout=TIMEOUT_SECONDS)
        except asyncio.TimeoutError:
            await manager.broadcast_error(session_id, "Execution timed out (30s limit)")
            container.kill()

        # Get exit code
        result = container.wait()
        exit_code = result.get("StatusCode", -1)

        if exit_code == 0:
            await manager.broadcast_status(session_id, "completed")
        else:
            await manager.broadcast_status(session_id, "error")

    except Exception as e:
        await manager.broadcast_error(session_id, f"Executor error: {str(e)}")
        await manager.broadcast_status(session_id, "error")

    finally:
        # Always clean up
        shutil.rmtree(tmpdir, ignore_errors=True)
        try:
            container.remove(force=True)
        except Exception:
            pass
