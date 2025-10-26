from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    """
    Serializes and deserializes Calculation instances.
    """
    class Meta:
        model = Calculation
        fields = ['id', 'num1', 'num2', 'operation', 'result', 'timestamp']
        read_only_fields = ['id', 'result', 'timestamp']

    def validate_operation(self, value):
        """
        Check that the operation is one of the allowed choices.
        """
        allowed_operations = ['add', 'subtract', 'multiply', 'divide']
        if value not in allowed_operations:
            raise serializers.ValidationError("Invalid operation. Allowed operations are: add, subtract, multiply, divide.")
        return value

    def create(self, validated_data):
        """
        Override the create method to perform the calculation and store the result.
        """
        num1 = validated_data['num1']
        num2 = validated_data['num2']
        operation = validated_data['operation']

        try:
            if operation == 'add':
                result = num1 + num2
            elif operation == 'subtract':
                result = num1 - num2
            elif operation == 'multiply':
                result = num1 * num2
            elif operation == 'divide':
                if num2 == 0:
                    raise serializers.ValidationError("Division by zero is not allowed.")
                result = num1 / num2
            else:
                raise serializers.ValidationError("Invalid operation.")

            validated_data['result'] = result
            return Calculation.objects.create(**validated_data)

        except Exception as e:
             raise serializers.ValidationError(str(e))