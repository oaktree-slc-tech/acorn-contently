// Guru Labs - Backbone.js Sync Method (Guru Labs CMS)
// Copyright 2013 - Rob Oakes <roakes@gurulabs.com>
// All rights reserved
// Requirements - jQuery, Underscore.js, CMS Base, 

var keyVal = function(key, val) {
	return { field : key, value : val }
}

var apiUpdates = function(model, attrlist) {
	var updates = [];
	_.each(attrlist, function(attr) { updates.push(keyVal(attr, model.get(attr))); });
	return updates;
}

var modifiedData = function(model) {
	var changes = [];
	if (model.changedAttributes()) changes = apiUpdates(model, _.keys(model.changedAttributes()));
	return changes;
}

var GuruContentSync = function(method, model, options) {
	options || (options = {});
	var mdata;

	switch (method) {
		case 'create':
			var mchanges = apiUpdates(model, model.requiredFields());
			mdata = model.apiRequest(mchanges);
			mdata['create'] = true;
			break;

		case 'update':
			var mchanges = modifiedData(model);
			mdata = model.apiRequest(mchanges);
			mdata['update'] = true;
			break;

		case 'delete':
			var mdata = model.apiRequest();
			mdata['remove'] = true;
			break;

		case 'read':
			break;
	}

	// Send request to the server
	if (!_.isUndefined(mdata)) {
		if (!_.isUndefined(model.url())) {
				var rrequest = $.post(model.url(), JSON.stringify(mdata), 
				function(response){
					if (_.has(response, 'status')) {
						if (response.status == 'success') {
							if (_.isFunction(options.success)) options.success(response);
							if (method == 'update') model.trigger('server:update');
						}
						model.trigger('server:sync', response);
						if (!_.isUndefined(response.pk) & (model.isNew())) model.set('id', response.pk);
					}
			}, 'json');
			// Process API errors
			rrequest.fail(function(jqXHR, textStatus, errorThrown){
				if (_.isFunction(options.error)) options.error(model, jqXHR, options);
			});
		}
	}
};