from django.conf.urls import patterns, include, url
from django.views.generic import DetailView
from models import PreviousVersion

TEMPLATE_CONTEXT_PROCESSORS = (
	'django.contrib.auth.context_processors.auth',
)

urlpatterns = patterns('content.views',
	url(r'^$', 'hello'),
	url(r'^images/upload$', 'uploadNewImage'),
	url(r'^images/recent/(?P<timeperiod>.+)$', 'recentImages'),
	url(r'^pversion/view/(?P<pk>.+)$', 
		DetailView.as_view(
			model=PreviousVersion,
			template_name='pversions-view.html',
			context_object_name='pversion'), name='pversion-view'),
	url(r'^pversion/(?P<action>.+)/(?P<pvid>.+)$', 'previousVersion'),
	)