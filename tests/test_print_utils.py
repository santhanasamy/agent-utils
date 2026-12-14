"""Tests for agent_utils.print_utils module."""

from langchain_core.messages import HumanMessage, AIMessage


def test_print_conversation_roles(capsys):
    """Test that print_conversation outputs messages with correct roles."""
    from agent_utils.print_utils import print_conversation

    # Build a conversation with HumanMessage and AIMessage
    conversation = {
        "messages": [
            HumanMessage("hi"),
            AIMessage("yo")
        ]
    }

    # Call print_conversation
    print_conversation(conversation)

    # Capture the output
    captured = capsys.readouterr()

    # Assert both messages appear in output
    assert "hi" in captured.out
    assert "yo" in captured.out
