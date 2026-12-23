def check_appointment_time(time):
    """
    Жазылу уақытын тексереді.
    Қолжетімді уақыт: 09:00-18:00.
    """ 
    if 9 <= time <= 18:
        return True
    return False