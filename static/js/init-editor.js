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
			var control_button = $(this);
			saveArticle(control_button);
		});
}

function saveArticle(update_control) {
	var article_data = $('fieldset').serialize();
	// Submit data to server
	var arequest = $.post(update_control.attr('ajax-url'), article_data,
		function(data){
			console.log('Response Received: ' + data);
			processArticleUpdate(data, update_control);
		});
	arequest.fail(function(data){
		console.log('Request Failed');
	});
}

function processArticleUpdate(data, update_control) {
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

		// Add previous version to version list
		if (rdata.hasOwnProperty('pversion')) {
			var div_container = $('#pversions-container');
			var container_tag = true;
			var moddate = new Date(rdata['pversion'].modified)
			if (div_container.attr('id') == 'pversions-container') {
				var container_tag = false
			} else { div_container = $('.submit-row') }
			var pversion_data = previousVersion({
				container_div : container_tag,
				pversion : {'id' : rdata['pversion'].id, 
					'modified' : moddate.toLocaleDateString() + ' ' 
						+ moddate.toLocaleTimeString(),
				},
			});
			if (container_tag) div_container.before(pversion_data);
			else div_container.append(pversion_data);
		}
		
		// Check if successful
		if (rdata['update-status'] == 'successful') {
			noty({'text' : 'Article saved successfully',
				timeout : 1500, type: 'success',
				callback: {
					onClose : function() {
						if (typeof update_control !== 'undefined') {
							if (update_control.attr('name') == '_save')
								window.location.href = '../';
						}
					},
				}
			});
		}
	} catch(err) { console.log('Error: ' + err); }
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
			air: true,
			airButtons: ['formatting', '|', 'bold', 'italic', 'deleted']
	});
	// Setup editor handlers, page notifications, submission events
	setupEditorHandlers(); setupNoty(); initFormSubmit();
});