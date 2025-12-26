
attrList = [
    [
        {'attr': 'id', 'name': 'ID'},
        {'attr': 'name', 'name': 'Name'},
        {'attr': 'serial', 'name': 'Serial'},
        {'attr': 'uuid', 'name': 'UUID'}
    ],
    [
        {'attr': 'temperature', 'name': 'GPU temp.', 'suffix': 'C', 'transform': lambda x: x, 'precision': 0},
        {'attr': 'load', 'name': 'GPU util.', 'suffix': '%', 'transform': lambda x: x * 100, 'precision': 0},
        {'attr': 'memoryUtil', 'name': 'Memory util.', 'suffix': '%', 'transform': lambda x: x * 100, 'precision': 0}
    ],
    [
        {'attr': 'memoryTotal', 'name': 'Memory total', 'suffix': 'MB', 'precision': 0},
        {'attr': 'memoryUsed', 'name': 'Memory used', 'suffix': 'MB', 'precision': 0},
        {'attr': 'memoryFree', 'name': 'Memory free', 'suffix': 'MB', 'precision': 0}
    ],
    [
        {'attr': 'display_mode', 'name': 'Display mode'},
        {'attr': 'display_active', 'name': 'Display active'}
    ]
]
class GPU:
    def __init__(self, gpu):
        self._meta = {}
        self.refresh(gpu)

    def refresh(self, gpu):
        """Update GPU state from a new GPU object."""
        for group in attrList:
            for attr_def in group:
                attr_name = attr_def['attr']
                value = getattr(gpu, attr_name, None)

                # Apply transform if defined
                if 'transform' in attr_def and callable(attr_def['transform']):
                    value = attr_def['transform'](value)

                # Apply precision if defined
                if 'precision' in attr_def:
                    try:
                        value = round(value, attr_def['precision'])
                    except (TypeError, ValueError):
                        pass

                setattr(self, attr_name, value)
                self._meta[attr_name] = attr_def

    def get(self, attr_name, formatted=True):
        if not hasattr(self, attr_name):
            return None
        value = getattr(self, attr_name)
        if formatted:
            meta = self._meta.get(attr_name, {})
            suffix = meta.get('suffix', '')
            return f"{value}{suffix}" if suffix else str(value)
        return value

    def as_dict(self, formatted=True):
        data = {}
        for attr, meta in self._meta.items():
            if formatted:
                data[meta['name']] = self.get(attr, formatted=True)
            else:
                data[attr] = getattr(self, attr)
        return data

    def as_pretty_list(self):
        return [f"{meta['name']}: {self.get(attr, formatted=True)}"
                for attr, meta in self._meta.items()]

    def __str__(self):
        return "\n".join(self.as_pretty_list())
