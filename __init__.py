import datetime
from django.conf import settings


def utcNow():
	'''Return a UTC now object that matches the current timezone settings'''
	
	if settings.USE_TZ:
		return datetime.datetime.utcnow().replace(tzinfo=utc)
	return datetime.datetime.utcnow()