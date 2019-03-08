import os, logging, mimetypes

from .base import register

logger = logging.getLogger(__name__)


@register.filter
def media_mimetype(val, *args, **kwargs):
	'''	Attempt to retrieve the mimetye of the provided file
	'''
	mtype = mimetypes.guess_type(val)
	return mtype[0]


@register.filter
def media_file_ext(val, *args, **kwargs):
	'''	Attempt to retrieve the file extension of the provided file
	'''
	fpath, fext = os.path.splitext(val)
	return fext.lstrip('.')
	