from django.conf.urls import patterns, include, url

urlpatterns = patterns('content.views',
	url(r'^$', 'hello'),
	url(r'^images/upload$', 'uploadNewImage'),
	url(r'^images/recent/(?P<timeperiod>.+)$', 'recentImages')
	)