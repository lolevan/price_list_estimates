from rest_framework import serializers


class ExcelPreviewSerializer(serializers.Serializer):
    sheet_name = serializers.CharField()
    max_row = serializers.IntegerField()
    max_column = serializers.IntegerField()
    columns = serializers.ListField()
    rows = serializers.ListField()
