// Error and Troubleshooting
function reportError(obj, json) {
	console.log(obj);
	console.log(json);
}

function eventWithOverride(kevent, kfunction, kargs) {
	kevent.preventDefault();
	if (kargs == undefined) { kfunction(); }
	else { kfunction.apply(this, kargs); }
}

// Process an operation 
function ajaxOp(url_, action_, reload) {
	// Set default values of variables
	reload = typeof reload !== 'undefined' ? reload : false;
	// Create Ajax request
	var ajaxrequest = $.ajax({
		url : url_,
		type : 'get',
	});
	ajaxrequest.done(function (response, text_status, jqXHR) {
		// Parse response
		try{ 
			// Reload editing window
			request_data = eval("("+response+")");
			if (reload == true) { location.reload(true); }
		} catch(err) {
			console.error('Unable to send request: ' + err);
			alert('Unable to send request');
		}
	});
};

function setupEditorHandlers() {
	$('.pversions-restore').on('click', function(e) {
		eventWithOverride(e,
			ajaxOp,
			[$(e.target).attr('href'), 'restore', true]);
	});
	$('.pversions-delete').on('click', function(e) {
		eventWithOverride(e,
			ajaxOp,
			[$(e.target).attr('href'), 'delete', true]);
	})
}

$(document).ready( function() {
	// Hide main content label
	$("label[for='id_content']").css('display','None')
	// Configure redactor options
	$('#id_content').redactor(
		{
			imageUpload : '/content/images/upload',
			imageGetJson : '/content/images/recent/day',
			imageUploadErrorCallback : reportError,
	});
	setupEditorHandlers();
});