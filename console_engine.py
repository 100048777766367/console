"""Bodhi Console v2.0 — Live Andon Command Board & Dashboard Snapshot Publisher."""

from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.request
from datetime import datetime, timezone
from typing import Any

OWNER = os.environ.get("REPO_OWNER", "100048777766367")
ANDON_STATIONS: tuple[str, ...] = (
    "clean",
    "open",
    "tag",
    "verify",
    "storage",
    "choice",
    "investigation",
    "medicine",
    "cover",
    "on",
    "review",
    "testing",
    "release",
)


def fetch_raw_json(repo: str, path: str, branch: str = "main") -> dict[str, Any] | None:
    url = f"https://raw.githubusercontent.com/{OWNER}/{repo}/{branch}/{path}"
    req = urllib.request.Request(url, headers={"User-Agent": "Bodhi-Console-Andon/2.0"})
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                return data if isinstance(data, dict) else None
    except Exception as exc:
        print(f"⚠️ [ANDON FETCH] Không thể tải {repo}/{path}: {exc}")
    return None


def build_andon_state(
    health_report: dict[str, Any] | None,
    topology: dict[str, Any] | None,
    olfactory: dict[str, Any] | None,
) -> dict[str, Any]:
    fleet = (topology or {}).get("fleet") or []
    by_name = {str(n.get("name", "")): n for n in fleet if isinstance(n, dict)}

    station_rows: list[dict[str, Any]] = []
    for idx, st in enumerate(ANDON_STATIONS, start=1):
        node = by_name.get(st)
        if node is None:
            status = "⚪ UNKNOWN"
            ci_state = "unknown"
            age_hours = None
        else:
            health = str(node.get("health", ""))
            ci_state = str(node.get("ci_state", "unknown"))
            age_hours = node.get("age_hours")
            if "CI_FAIL" in health or ci_state == "failure":
                status = "🔴 FAULT"
            elif "RUNNING" in health:
                status = "🟡 RUNNING"
            elif "STANDBY_READY" in health or "HEALTHY" in health:
                status = "🟢 READY"
            else:
                status = "🟠 STALE"
        station_rows.append({
            "step": idx,
            "station": st,
            "status": status,
            "ci_state": ci_state,
            "age_hours": age_hours,
            "url": f"https://github.com/{OWNER}/{st}",
        })

    ts = int(time.time())
    health_score = float((health_report or {}).get("health_score", 0.0))
    hwm = (health_report or {}).get("high_water_mark") or {}
    cid = hashlib.shake_256(
        f"console_v2_{ts}_{health_score}_{len(fleet)}".encode("utf-8")
    ).hexdigest(64)

    return {
        "contract": "bodhi.console.v2",
        "identity": f"{OWNER}/console",
        "timestamp": ts,
        "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "cid": cid,
        "atlas_epoch": (health_report or {}).get("epoch"),
        "health_score": health_score,
        "high_water_mark": hwm,
        "total_nodes": len(fleet),
        "andon_stations": station_rows,
        "olfactory_assay": (olfactory or {}).get("molecular_assay"),
    }


def render_andon_board(andon: dict[str, Any]) -> None:
    print("=" * 80)
    print("🖥️ [CONSOLE ANDON ENGINE v2.0] BẢNG ĐIỀU KHỞI TRỰC QUAN TOÀN HỆ SINH THÁI")
    print("=" * 80)
    print(f"  Atlas Epoch: #{andon.get('atlas_epoch')} | Health Score: {andon['health_score']:.1f}% | Total Nodes: {andon['total_nodes']}")
    print("═" * 74)
    for row in andon["andon_stations"]:
        print(f"  [{row['step']:02d}] Trạm {row['station']:<15} ──► {row['status']:<12} (CI: {row['ci_state']})")
    print("═" * 74)


def persist_artifacts(
    andon: dict[str, Any],
    health_report: dict[str, Any] | None,
    topology: dict[str, Any] | None,
    olfactory: dict[str, Any] | None,
) -> None:
    os.makedirs("synapses", exist_ok=True)
    os.makedirs("dashboard", exist_ok=True)

    with open("synapses/andon_state.json", "w", encoding="utf-8") as f:
        json.dump(andon, f, indent=4, ensure_ascii=False)

    with open("synapse_forward.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "contract": "bodhi.console.v2",
                "identity": andon["identity"],
                "timestamp": andon["timestamp"],
                "atlas_epoch": andon["atlas_epoch"],
                "health_score": andon["health_score"],
                "cid": andon["cid"],
            },
            f,
            indent=4,
            ensure_ascii=False,
        )

    with open("dashboard/snapshot.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "generated_utc": andon["updated_utc"],
                "andon": andon,
                "health_report": health_report,
                "fleet_topology": topology,
                "olfactory": olfactory,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )

    rows_md = "\n".join(
        f"| `{r['step']:02d}` | **[{r['station']}]({r['url']})** | {r['status']} | `{r['ci_state']}` |"
        for r in andon["andon_stations"]
    )
    assay = andon.get("olfactory_assay") or {}
    chem_line = (
        f"**{assay.get('title')}** (`CID {assay.get('pubchem_cid')}`, `{assay.get('formula')}`, `{assay.get('classification')}`)"
        if assay
        else "Chưa có dữ liệu hóa học"
    )
    readme = f"""# 🖥️ BODHI CONSOLE v2.0 — MÀN HÌNH ANDON & ĐÀI CHỈ HUY TRỰC QUAN

> **Cập nhật:** `{andon['updated_utc']}` | **Atlas Epoch:** `#{andon.get('atlas_epoch')}` | **Homeostasis:** `{andon['health_score']:.1f}%` | **Tổng nút:** `{andon['total_nodes']}`
> **Cảm biến Khứu giác Hóa học (`olfactory`):** {chem_line}

## 🏭 Băng Chuyền Andon 13 Công Đoạn (Live Telemetry)

| Bước | Trạm Nhà Máy | Trạng Thái Andon | CI Gần Nhất |
| :---: | :--- | :---: | :---: |
{rows_md}

## 🌐 Giao Diện Điều Hành Trực Quan (`dashboard/index.html`)
- Mở tệp [`dashboard/index.html`](dashboard/index.html) (hoặc bật GitHub Pages cho nhánh `main`) để xem:
  - Đồng hồ Homeostasis & Biểu đồ **Đường Chéo Chứng Khoán (Monotonic High-Water Mark)**
  - Ma trận lọc tương tác **5 Phân hệ (85 nút Bodhi)**
  - Băng chuyền Andon 13 trạm & Panel phân tử hóa học `olfactory` (PubChem)
  - Lớp Bản đồ Hải Đăng Toàn Cầu tương thích **Google Maps Platform Maps JS API**
"""
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)


def main() -> None:
    health_report = fetch_raw_json("atlas", "synapses/health_report.json")
    topology = fetch_raw_json("atlas", "synapses/fleet_topology.json")
    olfactory = fetch_raw_json("olfactory", "synapse_forward.json")
    andon = build_andon_state(health_report, topology, olfactory)
    render_andon_board(andon)
    persist_artifacts(andon, health_report, topology, olfactory)
    print(f"✨ [CONSOLE v2.0] Đã cập nhật synapses/andon_state.json, dashboard/snapshot.json và README.md (CID: {andon['cid'][:16]}...)")


if __name__ == "__main__":
    main()
