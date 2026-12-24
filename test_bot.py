import unittest
from unittest.mock import Mock, call

from bot import HEADER, MileageSheet, poll, reply_for


def incoming(text="주유완료 0320"):
    return {
        "update_id": 8,
        "message": {
            "message_id": 20,
            "date": 1_704_124_800,  # 2024-01-01 16:00 UTC
            "chat": {"id": 42, "type": "private"},
            "from": {"id": 42},
            "text": text,
        },
    }


class BotTests(unittest.TestCase):
    def setUp(self):
        self.sheet = Mock(spec=MileageSheet)
        self.sheet.read.return_value = [["2024-01-01", "주유완료", 49_850, ""]]

    def test_no_cost_required_and_date_uses_korea_time(self):
        reply = reply_for(incoming(), 42, self.sheet)
        self.assertIn("50,320", reply)
        self.sheet.append.assert_called_once_with(["2024-01-02", "주유완료", 50_320, "tg:20"])

    def test_first_entry_needs_full_reading(self):
        self.sheet.read.return_value = []
        self.assertIn("첫 기록", reply_for(incoming(), 42, self.sheet))
        self.sheet.append.assert_not_called()
        reply_for(incoming("주유완료 49850"), 42, self.sheet)
        self.sheet.append.assert_called_once()

    def test_invalid_or_unrelated_input_does_not_touch_sheet(self):
        for text in ("정비 49850", "주유완료 123", "주유완료 0350원"):
            reply_for(incoming(text), 42, self.sheet)
        self.assertEqual(self.sheet.mock_calls, [])

    def test_uncertain_jump_or_malformed_last_row_never_writes(self):
        reply_for(incoming("주유완료 1851"), 42, self.sheet)
        for row in ([], ["today", "주유완료", "error"], ["today", "주유완료", 1]):
            self.sheet.read.return_value = [row]
            reply_for(incoming(), 42, self.sheet)
        self.sheet.append.assert_not_called()

    def test_only_owner_private_messages_can_read_or_write(self):
        for patch in (
            {"from": {"id": 99}},
            {"chat": {"id": 99, "type": "private"}},
            {"chat": {"id": 42, "type": "group"}},
            {"text": None},
        ):
            update = incoming()
            update["message"].update(patch)
            self.assertIsNone(reply_for(update, 42, self.sheet))
        self.assertIsNone(reply_for({"edited_message": incoming()["message"]}, 42, self.sheet))
        self.assertEqual(self.sheet.mock_calls, [])

    def test_replayed_message_is_not_appended_twice(self):
        self.sheet.append.side_effect = self.sheet.read.return_value.append
        reply_for(incoming(), 42, self.sheet)
        self.assertIn("이미", reply_for(incoming(), 42, self.sheet))
        self.sheet.append.assert_called_once()

    def test_poll_acknowledges_handled_updates(self):
        telegram = Mock(side_effect=[[incoming()], True, KeyboardInterrupt()])
        with self.assertRaises(KeyboardInterrupt):
            poll(telegram, 42, self.sheet)
        self.assertEqual(
            telegram.call_args_list[-1],
            call("getUpdates", offset=9, timeout=30, allowed_updates=["message"]),
        )

    def test_failed_append_does_not_report_success_or_acknowledge(self):
        self.sheet.append.side_effect = TimeoutError
        telegram = Mock(return_value=[incoming()])
        with self.assertRaises(TimeoutError):
            poll(telegram, 42, self.sheet)
        telegram.assert_called_once()


class SheetTests(unittest.TestCase):
    def test_header_required(self):
        session = Mock()
        session.get.return_value.json.return_value = {"values": [["unrelated"]]}
        with self.assertRaises(RuntimeError):
            MileageSheet(session, "example").read()
        session.post.assert_not_called()

    def test_api_reads_raw_numbers_and_appends_only_one_row(self):
        session = Mock()
        session.get.return_value.json.return_value = {"values": [HEADER]}
        session.post.return_value.json.return_value = {"updates": {"updatedRows": 1}}
        reply_for(incoming("주유완료 49850"), 42, MileageSheet(session, "example"))
        self.assertEqual(
            session.get.call_args.kwargs["params"]["valueRenderOption"], "UNFORMATTED_VALUE"
        )
        self.assertTrue(session.post.call_args.args[0].endswith(":append"))
        self.assertEqual(session.post.call_args.kwargs["params"]["valueInputOption"], "RAW")
        self.assertEqual(
            session.post.call_args.kwargs["json"]["values"],
            [["2024-01-02", "주유완료", 49_850, "tg:20"]],
        )

    def test_missing_write_confirmation_is_an_error(self):
        session = Mock()
        session.post.return_value.json.return_value = {"updates": {}}
        with self.assertRaises(RuntimeError):
            MileageSheet(session, "example").append(["2024-01-02", "주유완료", 49_850, ""])


if __name__ == "__main__":
    unittest.main()
