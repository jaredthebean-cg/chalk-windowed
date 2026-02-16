from datetime import datetime

from chalk.features import features, DataFrame, has_many, _
from chalk.streams import Windowed, windowed

@features
class Event:
    # Keys

    id: int
    session_id: str

    # Features

    name: str

    at: datetime


@features
class Session:
    # Keys

    id: str

    # Relationships

    # All the events for a given session
    # Given a Sesion with ID '<session_id>' this is equivalent to
    # `SELECT * FROM event_table WHERE session_id='<session_id>'`
    events: DataFrame[Event] = has_many(lambda: Session.id == Event.session_id)

    # Aggregate Features

    # Count of all the events for this session for all time
    # Given a Sesion with ID '<session_id>' this is equivalent to
    # `SELECT COUNT(id) FROM event_table WHERE session_id='<session_id>'`
    count_all_time: int = events[_.id].count()

    # Windowed


    # Count of all the events for this session for the window time period
    # Given a Sesion with ID '<session_id>' this is equivalent to
    # ```
    # SELECT COUNT(id) FROM event_table 
    #   WHERE session_id='<session_id>' AND
    #         at BETWEEN NOW() - 7d AND NOW() --imagined datetime syntax
    # ```
    count_7d: Windowed[int] = windowed(
        "7d",
        expression=_.events[
            _.id,
            _.at > _.chalk_window,
            _.at < _.chalk_now,
        ].count()
    )