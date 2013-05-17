// Requires jQuery, redactor, underscore.js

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

function initFormSubmit() {
	// Compile error message
	errorMessage = _.template($('#errorMessageTemplate').html());
	previousVersion = _.template($('#previousVersionTemplate').html());

	// Save and return to main page
	$('input[name=_save], input[name=_continue], input[name=_addanother]').on('click', 
		function(event){
			event.preventDefault();
			var article_data = $('fieldset').serialize();
			var control_button = $(this);

			// Submit data to server
			$.post($(this).attr('ajax-url'), article_data, function(data){
				console.log('Response Received: ' + data);
				try {
					// Parse response
					var rdata = JSON.parse(data);
					$('.errorlist').remove();

					// Check for errors
					if (!rdata['content-valid']) {
						// Clean any errors
						for (var i in rdata['form-errors']) {
							// Create error message
							var emessage = errorMessage({'field_name' : i, 
								'error_list' : rdata['form-errors'][i] });
							// Append to appropriate field
							$('.field-'+i).prepend(emessage);
						}
					}
					if (control_button.attr('name') == '_save') window.location.href = '../'
				} catch(err) { console.log('Error: ' + err); }
			});
		});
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
	initFormSubmit();
});