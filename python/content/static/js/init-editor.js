// Retrieve CSRF Token for Ajax Requests
var csrftoken = $.cookie('csrftoken');

function csrfSafeMethod(method) {
    // these HTTP methods do not require CSRF protection
    return (/^(GET|HEAD|OPTIONS|TRACE)$/.test(method));
}

// Setup Ajax Requests to add the CSRF token to the headers
$.ajaxSetup({
    crossDomain: false, 
    beforeSend: function(xhr, settings) {
        if (!csrfSafeMethod(settings.type)) {
            xhr.setRequestHeader("X-CSRFToken", csrftoken);
        }
    }
});

// Error and Troubleshooting
function reportError(obj, json) {
	console.log(obj);
	console.log(json);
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
});