"""Bloomberg source, through the official blpapi package.

It needs blpapi and a logged-in Terminal or a Server API on BLOOMBERG_HOST.
It was written from the course and could not be tested without a Terminal.
"""

import os
from datetime import date

import pandas as pd

from monitor.data.instruments import INSTRUMENTS
from monitor.data.source import SourceError, check_prices


class BloombergSource:
    name = "Bloomberg"

    def __init__(self) -> None:
        self.host = os.environ.get("BLOOMBERG_HOST", "localhost")
        self.port = int(os.environ.get("BLOOMBERG_PORT", "8194"))

    def history(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        try:
            import blpapi
        except ImportError as exc:
            raise SourceError("blpapi is not installed") from exc

        options = blpapi.SessionOptions()
        options.setServerHost(self.host)
        options.setServerPort(self.port)
        session = blpapi.Session(options)

        if not session.start() or not session.openService("//blp/refdata"):
            raise SourceError("no Bloomberg session")

        try:
            service = session.getService("//blp/refdata")
            request = service.createRequest("HistoricalDataRequest")
            request.append("securities", INSTRUMENTS[ticker].bloomberg)
            request.append("fields", "PX_LAST")
            request.set("startDate", start.strftime("%Y%m%d"))
            request.set("endDate", end.strftime("%Y%m%d"))
            session.sendRequest(request)
            rows = self._read(session, blpapi)
        finally:
            session.stop()

        frame = pd.DataFrame(rows, columns=["date", "close"]).set_index("date")
        frame.index = pd.to_datetime(frame.index)
        return check_prices(frame, ticker)

    @staticmethod
    def _read(session, blpapi) -> list[tuple]:
        """Responses are asynchronous and come in several events."""
        rows = []
        while True:
            event = session.nextEvent(10_000)
            if event.eventType() == blpapi.Event.TIMEOUT:
                raise SourceError("Bloomberg timeout")
            for message in event:
                if message.hasElement("securityData"):
                    data = message.getElement("securityData").getElement("fieldData")
                    for point in data.values():
                        rows.append(
                            (
                                point.getElementAsDatetime("date"),
                                point.getElementAsFloat("PX_LAST"),
                            )
                        )
            if event.eventType() == blpapi.Event.RESPONSE:
                return rows
