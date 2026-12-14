"""Utilities for printing conversation messages.

This module requires extra dependencies. Install with:
    pip install 'agent-utils[print]'
"""

try:
    from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
except ImportError as e:
    raise ImportError(
        "agent_utils.print_utils needs extra dependencies: pip install 'agent-utils[print]'"
    ) from e


def print_conversation(response_arg: dict[str, str]) -> None:
    width = 60
    for msg in response_arg["messages"]:
        if isinstance(msg, HumanMessage):
            print(f"{'🧑 ' + msg.content:<{width}}")
        elif isinstance(msg, AIMessage):
            if msg.content:
                print(f"{'🤖 ' + msg.content:>{width}}")
            elif msg.tool_calls:
                tool_name = msg.tool_calls[0]['name']
                print(f"{'🔧 calling: ' + tool_name:>{width}}")
        elif isinstance(msg, ToolMessage):
            print(f"{'⚙️ ' + msg.content:^{width}}")
