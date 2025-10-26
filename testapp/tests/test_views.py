from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

    def test_calculation_api_view_post_valid(self):
        """Test POST requests to CalculationAPIView with valid data"""
        url = reverse('calculation-list')
        data = {
            'num1': 10.5,
            'num2': 5.2,
            'operation': 'add'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['num1'], 10.5)
        self.assertEqual(response.data['num2'], 5.2)
        self.assertEqual(response.data['operation'], 'add')
        self.assertEqual(response.data['result'], 15.7)

    def test_calculation_api_view_post_invalid_operation(self):
        """Test POST requests to CalculationAPIView with invalid operation"""
        url = reverse('calculation-list')
        data = {
            'num1': 10.5,
            'num2': 5.2,
            'operation': 'invalid'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('operation', response.data)

    def test_calculation_api_view_get(self):
        """Test GET requests to CalculationAPIView"""
        Calculation.objects.create(num1=10.5, num2=5.2, operation='add', result=15.7)
        url = reverse('calculation-list')
        response = self.client.get(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['num1'], 10.5)

    def test_calculation_detail_api_view_get_valid(self):
        """Test GET requests to CalculationDetailAPIView with a valid id"""
        calculation = Calculation.objects.create(num1=10.5, num2=5.2, operation='add', result=15.7)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 10.5)
        self.assertEqual(response.data['num2'], 5.2)

    def test_calculation_detail_api_view_get_invalid(self):
        """Test GET requests to CalculationDetailAPIView with an invalid id"""
        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.get(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_calculation_detail_api_view_put_valid(self):
        """Test PUT requests to CalculationDetailAPIView with valid data"""
        calculation = Calculation.objects.create(num1=10.5, num2=5.2, operation='add', result=15.7)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        data = {
            'num1': 20.0,
            'num2': 10.0,
            'operation': 'subtract'
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 20.0)
        self.assertEqual(response.data['num2'], 10.0)
        self.assertEqual(response.data['operation'], 'subtract')

        updated_calculation = Calculation.objects.get(pk=calculation.pk)
        self.assertEqual(updated_calculation.num1, 20.0)
        self.assertEqual(updated_calculation.num2, 10.0)
        self.assertEqual(updated_calculation.operation, 'subtract')
        self.assertEqual(updated_calculation.result, 10.0)

    def test_calculation_detail_api_view_put_invalid(self):
       """Test PUT requests to CalculationDetailAPIView with invalid data"""
       calculation = Calculation.objects.create(num1=10.5, num2=5.2, operation='add', result=15.7)
       url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
       data = {
           'num1': 20.0,
           'num2': 10.0,
           'operation': 'invalid_op'  # Invalid operation
       }
       response = self.client.put(url, data, format='json')
       self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
       self.assertIn('operation', response.data)  # Check for the operation error.

    def test_calculation_detail_api_view_delete_valid(self):
        """Test DELETE requests to CalculationDetailAPIView with a valid id"""
        calculation = Calculation.objects.create(num1=10.5, num2=5.2, operation='add', result=15.7)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Calculation.objects.filter(pk=calculation.pk).exists())

    def test_calculation_detail_api_view_delete_invalid(self):
        """Test DELETE requests to CalculationDetailAPIView with an invalid id"""
        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.delete(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_add_tc_add_p_001(self):
      """TC-ADD-P-001: Perform standard floating-point addition"""
      url = reverse('calculation-list')
      data = {'num1': 10.5, 'num2': 5.2, 'operation': 'add'}
      response = self.client.post(url, data, format='json')
      self.assertEqual(response.status_code, status.HTTP_201_CREATED)
      self.assertEqual(response.data['result'], 15.7)

    def test_add_tc_add_p_002(self):
        """TC-ADD-P-002: Perform floating-point addition with negative and zero values"""
        url = reverse('calculation-list')
        data1 = {'num1': -7.3, 'num2': 7.3, 'operation': 'add'}
        response1 = self.client.post(url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response1.data['result'], 0.0)

        data2 = {'num1': 0.0, 'num2': 15.1, 'operation': 'add'}
        response2 = self.client.post(url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response2.data['result'], 15.1)

    def test_add_tc_add_n_001(self):
        """TC-ADD-N-001: Reject non-numeric input for floating-point addition"""
        url = reverse('calculation-list')
        data = {'num1': 'invalid_text', 'num2': 5.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_add_tc_add_n_002(self):
        """TC-ADD-N-002: Reject requests with missing required input parameters"""
        url = reverse('calculation-list')
        data1 = {'num1': 10.0, 'operation': 'add'}  # Missing num2
        response1 = self.client.post(url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response1.data)

        data2 = {'num2': 5.0, 'operation': 'add'}  # Missing num1
        response2 = self.client.post(url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response2.data)

    def test_subtract_sub_fr_pos_001(self):
        """SUB_FR_POS_001: Calculate correct positive difference"""
        url = reverse('calculation-list')
        data = {'num1': 10.5, 'num2': 3.2, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.3)

    def test_subtract_sub_fr_pos_002(self):
        """SUB_FR_POS_002: Calculate correct difference involving negative numbers and zero"""
        url = reverse('calculation-list')
        data = {'num1': -5.0, 'num2': 2.5, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -7.5)

    def test_subtract_sub_fr_neg_001(self):
        """SUB_FR_NEG_001: Reject non-numeric input"""
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 1.0, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_subtract_sub_fr_neg_002(self):
      """SUB_FR_NEG_002: Reject request when a required floating-point input parameter is missing"""
      url = reverse('calculation-list')
      data = {'num1': 5.0, 'operation': 'subtract'}  # Missing num2
      response = self.client.post(url, data, format='json')
      self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
      self.assertIn('num2', response.data)

    def test_multiply_fr_mult_pos_001(self):
      """FR-MULT-POS-001: Perform standard floating-point multiplication"""
      url = reverse('calculation-list')
      data = {'num1': 2.5, 'num2': 3.0, 'operation': 'multiply'}
      response = self.client.post(url, data, format='json')
      self.assertEqual(response.status_code, status.HTTP_201_CREATED)
      self.assertEqual(response.data['result'], 7.5)

    def test_multiply_fr_mult_pos_002(self):
      """FR-MULT-POS-002: Perform floating-point multiplication with negative operand"""
      url = reverse('calculation-list')
      data = {'num1': -2.0, 'num2': 4.0, 'operation': 'multiply'}
      response = self.client.post(url, data, format='json')
      self.assertEqual(response.status_code, status.HTTP_201_CREATED)
      self.assertEqual(response.data['result'], -8.0)

    def test_multiply_fr_mult_neg_001(self):
        """FR-MULT-NEG-001: Reject non-numeric operand input"""
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 3.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_multiply_fr_mult_neg_002(self):
        """FR-MULT-NEG-002: Reject missing required operand"""
        url = reverse('calculation-list')
        data = {'num1': 5.0, 'operation': 'multiply'}  # Missing num2
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_divide_div_pos_001(self):
        """DIV-POS-001: Perform standard floating-point division"""
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 2.5, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 4.0)

    def test_divide_div_pos_002(self):
        """DIV-POS-002: Perform floating-point division with various valid inputs"""
        url = reverse('calculation-list')
        data1 = {'num1': -15.0, 'num2': 3.0, 'operation': 'divide'}
        response1 = self.client.post(url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response1.data['result'], -5.0)

        data2 = {'num1': 20.0, 'num2': -4.0, 'operation': 'divide'}
        response2 = self.client.post(url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response2.data['result'], -5.0)

        data3 = {'num1': 0.0, 'num2': 7.0, 'operation': 'divide'}
        response3 = self.client.post(url, data3, format='json')
        self.assertEqual(response3.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response3.data['result'], 0.0)

    def test_divide_div_neg_001(self):
        """DIV-NEG-001: Reject division by zero"""
        url = reverse('calculation-list')
        data = {'num1': 5.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
        self.assertEqual(response.data['non_field_errors'][0], "Division by zero is not allowed.")

    def test_divide_div_neg_002(self):
        """DIV-NEG-002: Reject non-numeric input for denominator"""
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 'invalid_text', 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_put_with_invalid_pk(self):
        """Tests that PUT requests with an invalid PK return a 404"""
        url = reverse('calculation-detail', kwargs={'pk': 999})
        data = {'num1': 10.0, 'num2': 'invalid_text', 'operation': 'divide'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_with_invalid_pk(self):
        """Tests that DELETE requests with an invalid PK return a 404"""
        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.delete(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)