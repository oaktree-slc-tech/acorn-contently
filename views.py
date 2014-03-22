# Content Views
# AJAX File Upload - Update Image Metadata
import sys, datetime, json, content
from django.utils.timezone import utc

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required

from django.views.decorators.csrf import csrf_exempt

from django.http import HttpResponse, Http404
from django.http import HttpResponseBadRequest, HttpResponseForbidden
from django.http import HttpResponseNotAllowed, HttpResponseRedirect
from django.shortcuts import render_to_response
from django.template import Context, loader, RequestContext

from guru.views import GuruApiCreateView, GuruApiRestView

# from models import SiteImage, SiteContent, PreviousVersion
# from .models import SiteImage

DATETIME_TIMEPERIODS = {'day' : datetime.timedelta(days=1),
	'month' : datetime.timedelta(days=30),
	'year' : datetime.timedelta(days=365)}
DATE_FORMAT = "%Y - %B %d"


# @staff_member_required
# def uploadNewImage(request):
# 	'''Ajax view able to process image uploads'''

# 	response_ = {}
# 	# Check to see if image data is available, write to disk
# 	if request.method == 'POST':
# 		try:

# 			# Iterate through all files included in the request
# 			for file_ in request.FILES:
# 				file_obj = request.FILES[file_]
# 				file_imagemodel = SiteImage(title=file_obj.name, 
# 					imagefile=file_obj,
# 					created=content.utcNow())
# 				file_imagemodel.save()
# 				response_['filelink'] = file_imagemodel.htmlimage.url
		
# 		# Error encountered during upload, return with error code
# 		except: response_['error'] = unicode(sys.exc_info())

# 	return HttpResponse(json.dumps(response_))


# @staff_member_required
# def recentImages(request, timeperiod):
# 	'''Ajax view which returns a JSON element of the images uploaded
# 		in the past 24 hours'''
	
# 	response_ = []
# 	try:
# 		# Query database for images uploaded within the time period
# 		period_ = DATETIME_TIMEPERIODS[timeperiod]
# 		now_ = content.utcNow()
# 		recent_images = SiteImage.objects.filter(created__gte=now_-period_)
# 		for image_ in recent_images:
# 			image_data = {
# 				'title' : image_.title,
# 				'image' : image_.htmlimage.url, 
# 				'folder' : datetime.datetime.strftime(image_.created, DATE_FORMAT),
# 				'thumb' : image_.thumbnail.url,
# 			}
# 			response_.append(image_data)

# 	except: response_.append({'error' : unicode(sys.exc_info())})
	
# 	return HttpResponse(json.dumps(response_))

# @staff_member_required
# def previousVersion(request, pvid, action=None):
# 	'''Ajax view which is able to return HTML for a previous version'''

# 	response_ = {}

# 	# Try to find the requested previous version
# 	try: pv_ = PreviousVersion.objects.get(pk=pvid)
# 	except: 
# 		print sys.exc_info()
# 		response_['error'] = 'Unable to find the specified version'
# 		return HttpResponse(json.dumps(respons_))
		
# 	# Delete the previous version from the database
# 	if action == 'delete':
# 		response_['operation'] = 'delete'
# 		try: 
# 			pv_.delete()
# 			response_['status'] = 'successful'
# 		except:
# 			print sys.exc_info()
# 			response_['status'] = 'failed'
# 			response_['error'] = 'Unable to remove item from database'

# 	# Restore the previous version
# 	elif action == 'restore':
# 		response_['operation'] = 'restore'
# 		try:
# 			# Update entry and save to database
# 			pv_.entry.content = pv_.content
# 			pv_.entry.modified = content.utcNow()
# 			pv_.entry.save()
# 			response_['status'] = 'successful'
# 		except:
# 			print sys.exc_info()
# 			response_['status'] = 'failed'
# 			response_['error'] = 'Unable to restore previous version of content'

# 	return HttpResponse(json.dumps(response_))
