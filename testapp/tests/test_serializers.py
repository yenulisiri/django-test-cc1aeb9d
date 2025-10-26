from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        """Test serializer with valid data"""
        data = {
            'num1': 10.5,
            'num2': 5.2,
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['num1'], 10.5)
        self.assertEqual(validated_data['num2'], 5.2)
        self.assertEqual(validated_data['operation'], 'add')
        calculation = serializer.create(validated_data)
        self.assertEqual(calculation.result, 15.7)

    def test_serializer_invalid_data_invalid_operation(self):
        """Test serializer with invalid data (invalid operation)"""
        data = {
            'num1': 10.5,
            'num2': 5.2,
            'operation': 'invalid'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)

    def test_serializer_invalid_data_division_by_zero(self):
        """Test serializer with invalid data (division by zero)"""
        data = {
            'num1': 10.5,
            'num2': 0.0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_serializer_validate_operation_valid(self):
        """Test the validate_operation method with a valid operation"""
        serializer = CalculationSerializer()
        validated_operation = serializer.validate_operation('add')
        self.assertEqual(validated_operation, 'add')

    def test_serializer_validate_operation_invalid(self):
        """Test the validate_operation method with an invalid operation"""
        serializer = CalculationSerializer()
        with self.assertRaises(ValidationError) as context:
            serializer.validate_operation('invalid_operation')
        self.assertEqual(str(context.exception), "['Invalid operation. Allowed operations are: add, subtract, multiply, divide.']")