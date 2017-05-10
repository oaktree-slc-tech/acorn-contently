from django.conf.urls import include, url
from django.views.generic import DetailView
from models import PreviousVersion

TEMPLATE_CONTEXT_PROCESSORS = (
	'django.contrib.auth.context_processors.auth',
)
