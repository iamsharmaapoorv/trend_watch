from tests.helpers import five, ts
from tests.test_live import Harness as _Harness
import trend_watch as tw


class VixTests(_Harness):
    def vix_at(self, hm):
        return tw.run_vix(ts(hm), self.send, sources=(("fake", self.source),), retry_wait=0)

    def test_message_has_value_change_range_and_time(self):
        self.candles["INDIAVIX"] = (five("15:25", [12.5], 12.4, day="2026-11-17")
                                    + five("09:15", [13.0, 12.8, 13.0], 12.6))
        self.assertTrue(self.vix_at("09:30"))
        self.assertEqual(self.sent, ["📊 India VIX 13.00 (+0.50, +4.0% vs previous close 12.50)\n"
                                     "Today's range 11.60 to 14.00. As of 09:30 IST."])

    def test_no_previous_session(self):
        self.candles["INDIAVIX"] = five("09:15", [13.0, 12.8, 13.0], 12.6)
        self.vix_at("09:30")
        self.assertIn("India VIX 13.00\n", self.sent[0])

    def test_holiday_is_silent(self):
        self.candles["INDIAVIX"] = five("15:25", [12.5], 12.4, day="2026-11-17")
        self.assertFalse(self.vix_at("09:30"))
        self.assertEqual(self.sent, [])

    def test_failed_sources_send_a_warning(self):
        self.candles["INDIAVIX"] = RuntimeError("down")
        self.vix_at("12:30")
        self.assertIn("unavailable", self.sent[0])

    def test_undelivered_is_reported(self):
        self.candles["INDIAVIX"] = five("09:15", [13.0, 12.8, 13.0], 12.6)
        self.fail = True
        self.assertFalse(self.vix_at("09:30"))
