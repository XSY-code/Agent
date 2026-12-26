"""星河科技内部资料 MCP 服务器（教学用，只用 Python 标准库）。

传输：stdio
原语：tools / resources / prompts

运行：python examples/xinghe_server.py
注意：stdio 服务器不能往 stdout 打印日志，日志只能写 stderr。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.jsonrpc import (  # noqa: E402
    INTERNAL_ERROR,
    INVALID_PARAMS,
    INVALID_REQUEST,
    METHOD_NOT_FOUND,
    PARSE_ERROR,
    RESOURCE_NOT_FOUND,
    dumps,
    error,
    loads,
    result,
)
from common.paths import DOCS_DIR  # noqa: E402

PROTOCOL_VERSION = "2025-11-25"
SERVER_INFO = {"name": "xinghe-notes", "version": "0.1.0"}

DOC_META = {
    "01_组织架构.txt": {
        "uri": "xinghe://docs/org",
        "name": "组织架构",
        "description": "部门、人员和汇报关系",
    },
    "02_系统与供应商.txt": {
        "uri": "xinghe://docs/systems",
        "name": "系统与供应商",
        "description": "差旅系统、云栈科技、途安信息",
    },
    "03_故障记录.txt": {
        "uri": "xinghe://docs/incident",
        "name": "故障记录",
        "description": "INC-2026-1220 酒店查询失败",
    },
    "04_采购政策.txt": {
        "uri": "xinghe://docs/policy",
        "name": "采购政策",
        "description": "常规采购、紧急采购、合同变更",
    },
    "05_差旅报销.txt": {
        "uri": "xinghe://docs/travel",
        "name": "差旅报销",
        "description": "一线城市住宿上限",
    },
}


def log(message: str) -> None:
    print(message, file=sys.stderr, flush=True)


def load_docs() -> dict[str, str]:
    docs: dict[str, str] = {}
    for filename in DOC_META:
        path = DOCS_DIR / filename
        docs[filename] = path.read_text(encoding="utf-8")
    return docs


DOCS = load_docs()
URI_TO_FILE = {meta["uri"]: filename for filename, meta in DOC_META.items()}


TOOLS = [
    {
        "name": "search_notes",
        "title": "搜索内部资料",
        "description": "在星河科技内部资料中按关键词搜索，返回匹配的文档名和摘录。当需要查找组织、供应商、故障或制度原文时使用。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "要搜索的关键词，例如 赵敏、途安信息、紧急采购",
                }
            },
            "required": ["keyword"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_incident",
        "title": "读取故障记录",
        "description": "按故障编号读取故障记录。当前样例只有 INC-2026-1220。当用户询问某次故障经过、原因或临时方案时使用。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "incident_id": {
                    "type": "string",
                    "description": "故障编号，例如 INC-2026-1220",
                }
            },
            "required": ["incident_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "who_approves",
        "title": "查询批准人",
        "description": "根据事项类型返回批准人或会签要求。支持 emergency_purchase、regular_purchase、contract_change。当需要判断谁能批准采购或合同变更时使用。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "case_type": {
                    "type": "string",
                    "enum": [
                        "emergency_purchase",
                        "regular_purchase",
                        "contract_change",
                    ],
                    "description": "事项类型",
                }
            },
            "required": ["case_type"],
            "additionalProperties": False,
        },
    },
]


PROMPTS = [
    {
        "name": "incident_briefing",
        "title": "故障简报",
        "description": "根据故障编号生成一份给值班经理的简报提示。",
        "arguments": [
            {
                "name": "incident_id",
                "description": "故障编号，例如 INC-2026-1220",
                "required": True,
            }
        ],
    }
]


def list_resources() -> list[dict[str, Any]]:
    resources = []
    for filename, meta in DOC_META.items():
        resources.append(
            {
                "uri": meta["uri"],
                "name": meta["name"],
                "description": meta["description"],
                "mimeType": "text/plain",
                "size": len(DOCS[filename].encode("utf-8")),
            }
        )
    return resources


def text_result(text: str, *, is_error: bool = False) -> dict[str, Any]:
    payload: dict[str, Any] = {"content": [{"type": "text", "text": text}]}
    if is_error:
        payload["isError"] = True
    return payload


def call_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "search_notes":
        keyword = str(arguments.get("keyword", "")).strip()
        if not keyword:
            return text_result("keyword 不能为空。", is_error=True)
        hits: list[str] = []
        for filename, text in DOCS.items():
            if keyword in text:
                snippet = next(
                    (line.strip() for line in text.splitlines() if keyword in line),
                    text.splitlines()[0],
                )
                hits.append(f"{filename}: {snippet}")
        if not hits:
            return text_result(f"没有找到包含“{keyword}”的资料。", is_error=True)
        return text_result("\n".join(hits))

    if name == "get_incident":
        incident_id = str(arguments.get("incident_id", "")).strip()
        text = DOCS["03_故障记录.txt"]
        if incident_id not in text:
            return text_result(
                f"未找到故障 {incident_id}。当前样例编号是 INC-2026-1220。",
                is_error=True,
            )
        return text_result(text)

    if name == "who_approves":
        case_type = str(arguments.get("case_type", "")).strip()
        mapping = {
            "emergency_purchase": "紧急采购必须由采购部经理赵敏批准。系统负责人李雷只负责技术切换。",
            "regular_purchase": "常规采购由需求部门经理提出，采购部备案。金额低于 2 万元。",
            "contract_change": "合同主体或接口范围变更需要法务会签。",
        }
        if case_type not in mapping:
            return text_result(
                "case_type 只能是 emergency_purchase、regular_purchase 或 contract_change。",
                is_error=True,
            )
        return text_result(mapping[case_type])

    raise KeyError(name)


def get_prompt(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name != "incident_briefing":
        raise KeyError(name)
    incident_id = str(arguments.get("incident_id", "")).strip()
    if not incident_id:
        raise ValueError("缺少必填参数 incident_id")
    incident = call_tool("get_incident", {"incident_id": incident_id})
    incident_text = incident["content"][0]["text"]
    return {
        "description": "故障简报提示",
        "messages": [
            {
                "role": "user",
                "content": {
                    "type": "text",
                    "text": (
                        "请根据下面的故障记录，写一份给值班经理的简报。"
                        "必须包含：现象、原因、临时方案、还需要谁批准。\n\n"
                        f"{incident_text}"
                    ),
                },
            }
        ],
    }


class XingheServer:
    def __init__(self) -> None:
        self.initialized = False
        self.ready = False

    def handle(self, message: dict[str, Any]) -> dict[str, Any] | None:
        if message.get("jsonrpc") != "2.0":
            return error(message.get("id"), INVALID_REQUEST, "jsonrpc 必须是 2.0")

        method = message.get("method")
        msg_id = message.get("id")
        params = message.get("params") or {}
        is_notification = "id" not in message

        if not isinstance(method, str):
            if is_notification:
                return None
            return error(msg_id, INVALID_REQUEST, "缺少 method")

        if method == "initialize":
            return self._initialize(msg_id, params)
        if method == "notifications/initialized":
            self.ready = True
            return None
        if method == "notifications/cancelled":
            return None

        if not self.ready:
            if is_notification:
                return None
            return error(msg_id, INVALID_REQUEST, "尚未完成 initialize / initialized")

        try:
            if method == "ping":
                return result(msg_id, {})
            if method == "tools/list":
                return result(msg_id, {"tools": TOOLS})
            if method == "tools/call":
                return result(msg_id, self._tools_call(params))
            if method == "resources/list":
                return result(msg_id, {"resources": list_resources()})
            if method == "resources/read":
                return result(msg_id, self._resources_read(params))
            if method == "prompts/list":
                return result(msg_id, {"prompts": PROMPTS})
            if method == "prompts/get":
                return result(msg_id, get_prompt(params.get("name", ""), params.get("arguments") or {}))
        except KeyError as exc:
            missing = str(exc).strip("'")
            if method == "tools/call":
                return error(msg_id, INVALID_PARAMS, f"Unknown tool: {missing}")
            if method == "prompts/get":
                return error(msg_id, INVALID_PARAMS, f"Unknown prompt: {missing}")
            if method == "resources/read":
                return error(
                    msg_id,
                    RESOURCE_NOT_FOUND,
                    "Resource not found",
                    {"uri": missing},
                )
            return error(msg_id, METHOD_NOT_FOUND, f"Method not found: {method}")
        except ValueError as exc:
            return error(msg_id, INVALID_PARAMS, str(exc))
        except Exception as exc:  # noqa: BLE001
            log(f"internal error: {exc}")
            return error(msg_id, INTERNAL_ERROR, "Internal error")

        if is_notification:
            return None
        return error(msg_id, METHOD_NOT_FOUND, f"Method not found: {method}")

    def _initialize(self, msg_id: Any, params: dict[str, Any]) -> dict[str, Any]:
        requested = params.get("protocolVersion", PROTOCOL_VERSION)
        version = requested if requested == PROTOCOL_VERSION else PROTOCOL_VERSION
        self.initialized = True
        return result(
            msg_id,
            {
                "protocolVersion": version,
                "capabilities": {
                    "tools": {},
                    "resources": {},
                    "prompts": {},
                },
                "serverInfo": SERVER_INFO,
                "instructions": "这是星河科技内部资料教学服务器。先 list，再 call / read / get。",
            },
        )

    def _tools_call(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params.get("name")
        if not isinstance(name, str) or not name:
            raise ValueError("tools/call 需要 params.name")
        arguments = params.get("arguments") or {}
        if not isinstance(arguments, dict):
            raise ValueError("params.arguments 必须是对象")
        known = {tool["name"] for tool in TOOLS}
        if name not in known:
            raise KeyError(name)
        return call_tool(name, arguments)

    def _resources_read(self, params: dict[str, Any]) -> dict[str, Any]:
        uri = params.get("uri")
        if not isinstance(uri, str) or not uri:
            raise ValueError("resources/read 需要 params.uri")
        filename = URI_TO_FILE.get(uri)
        if filename is None:
            raise KeyError(uri)
        return {
            "contents": [
                {
                    "uri": uri,
                    "mimeType": "text/plain",
                    "text": DOCS[filename],
                }
            ]
        }


def configure_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass


def main() -> None:
    configure_stdio()
    server = XingheServer()
    log("xinghe-notes MCP server started on stdio")
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            message = loads(line)
        except json.JSONDecodeError:
            sys.stdout.write(dumps(error(None, PARSE_ERROR, "Parse error")) + "\n")
            sys.stdout.flush()
            continue
        try:
            response = server.handle(message)
        except Exception as exc:  # noqa: BLE001
            log(f"handler crashed: {exc}")
            response = error(message.get("id"), INTERNAL_ERROR, "Internal error")
        if response is not None:
            sys.stdout.write(dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
