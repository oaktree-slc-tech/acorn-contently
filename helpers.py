from collections import OrderedDict

import yaml
import yaml.constructor
try: from yaml import CLoader as YamlLoader, CDumper as YamlDumper
except ImportError: from yaml import Loader as YamlLoader, Dumper as YamlDumper


class OrderedYamlLoader(YamlLoader):
	'''	YAML loader that maintains the ordering of keys
	'''
	object_pairs_hook = OrderedDict


	def __init__(self, *args, **kwargs):
		super(OrderedYamlLoader, self).__init__(*args, **kwargs)

		self.add_constructor(u'tag:yaml.org,2002:map', type(self).construct_yaml_map)
		self.add_constructor(u'tag:yaml.org,2002:omap', type(self).construct_yaml_map)

	def construct_yaml_map(self, node):
		'''	Build the key/value representation of the YAML data
		'''
		# Create and yield empty structure
		data = self.object_pairs_hook()
		yield data

		# Generate the object representation of the node and update the data
		value = self.construct_mapping(node)
		data.update(value)

	def construct_mapping(self, node, deep=False):
		'''	Create the YAML mapping for the provided node
		'''
		if isinstance(node, yaml.MappingNode):
			self.flatten_mapping(node)
		else:
			raise yaml.constructor.ConstructorError(None, None,
				'Expected a mapping node, but found %s' % node.id, node.start_mark)

		# Create ordered representation of the node
		mapping = self.object_pairs_hook()
		for key_node, value_node in node.value:

			# Create the object representation of the key
			key = self.construct_object(key_node, deep=deep)

			# Ensure that the key value can be hashed by Python
			try: hash(key)
			except TypeError as exc:
				raise yaml.constructor.ConstructorError('while constructing a mapping',
					node.start_mark, 'found unacceptable key (%s)' % exc, key_node.start_mark)
			
			# Create the object representation of the value and assign to key
			value = self.construct_object(value_node, deep=deep)
			mapping[key] = value
		
		return mapping
