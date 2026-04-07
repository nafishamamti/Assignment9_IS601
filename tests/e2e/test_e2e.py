# tests/e2e/test_e2e.py

import pytest  # Import the pytest framework for writing and running tests
import re
from playwright.sync_api import expect

# The following decorators and functions define E2E tests for the FastAPI calculator application.

@pytest.mark.e2e
def test_hello_world(page, base_url):
    """
    Test that the homepage displays "Hello World".

    This test verifies that when a user navigates to the homepage of the application,
    the main header (`<h1>`) correctly displays the text "Hello World". This ensures
    that the server is running and serving the correct template.
    """
    # Navigate the browser to the homepage URL of the FastAPI application.
    page.goto(base_url)
    
    # Wait for the heading text to ensure the page is fully rendered before asserting.
    expect(page.locator('h1')).to_have_text('Hello World')

@pytest.mark.e2e
def test_calculator_add(page, base_url):
    """
    Test the addition functionality of the calculator.

    This test simulates a user performing an addition operation using the calculator
    on the frontend. It fills in two numbers, clicks the "Add" button, and verifies
    that the result displayed is correct.
    """
    # Navigate the browser to the homepage URL of the FastAPI application.
    page.goto(base_url)
    
    # Fill in the first number input field (with id 'a') with the value '10'.
    page.fill('#a', '10')
    
    # Fill in the second number input field (with id 'b') with the value '5'.
    page.fill('#b', '5')
    
    # Click the Add button and wait for the async result to appear.
    page.get_by_role("button", name="Add").click()
    
    # Wait for the result text instead of reading immediately after click.
    expect(page.locator('#result')).to_have_text(re.compile(r'Result:\s*15(?:\.0)?'))

@pytest.mark.e2e
def test_calculator_divide_by_zero(page, base_url):
    """
    Test the divide by zero functionality of the calculator.

    This test simulates a user attempting to divide a number by zero using the calculator.
    It fills in the numbers, clicks the "Divide" button, and verifies that the appropriate
    error message is displayed. This ensures that the application correctly handles invalid
    operations and provides meaningful feedback to the user.
    """
    # Navigate the browser to the homepage URL of the FastAPI application.
    page.goto(base_url)
    
    # Fill in the first number input field (with id 'a') with the value '10'.
    page.fill('#a', '10')
    
    # Fill in the second number input field (with id 'b') with the value '0', attempting to divide by zero.
    page.fill('#b', '0')
    
    # Click the Divide button and wait for the async result to appear.
    page.get_by_role("button", name="Divide").click()
    
    # Wait for the error text instead of reading immediately after click.
    expect(page.locator('#result')).to_have_text('Error: Cannot divide by zero!')
