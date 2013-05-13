import datetime
from django.conf import settings
from django.utils.timezone import utc

def utcNow():
	'''Return a UTC now object that matches the current timezone settings'''
	
	if settings.USE_TZ:
		return datetime.datetime.utcnow().replace(tzinfo=utc)
	return datetime.datetime.utcnow()