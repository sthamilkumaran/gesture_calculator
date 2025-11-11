class Calculator:
    def __init__(self):
        self.reset()
        
    def reset(self):
        """Reset calculator state"""
        self.current_input = ""
        self.result = 0
        self.operation = None
        self.operand1 = None
        self.operand2 = None
        self.display_text = "0"
        self.last_operation = None
        self.should_reset_display = False
        
    def add_digit(self, digit):
        """Add a digit to current input"""
        if self.should_reset_display:
            self.current_input = ""
            self.should_reset_display = False
            
        if self.current_input == "0" and digit != ".":
            self.current_input = str(digit)
        else:
            self.current_input += str(digit)
        
        self.display_text = self.current_input
        
    def add_operation(self, op):
        """Add an operation (+, -, *, /)"""
        if self.current_input == "":
            return
            
        if self.operand1 is None:
            self.operand1 = float(self.current_input)
        elif self.operation is not None and not self.should_reset_display:
            # Perform the pending operation
            self.operand2 = float(self.current_input)
            self.calculate()
            self.operand1 = float(self.display_text)
            
        self.operation = op
        self.current_input = ""
        self.should_reset_display = True
        
    def calculate(self):
        """Perform calculation"""
        if self.operand1 is None or self.operation is None:
            return
            
        if self.current_input != "":
            self.operand2 = float(self.current_input)
            
        if self.operand2 is None:
            return
            
        try:
            if self.operation == "+":
                result = self.operand1 + self.operand2
            elif self.operation == "-":
                result = self.operand1 - self.operand2
            elif self.operation == "*":
                result = self.operand1 * self.operand2
            elif self.operation == "/":
                if self.operand2 == 0:
                    self.display_text = "Error: Division by zero"
                    self.reset()
                    return
                result = self.operand1 / self.operand2
            else:
                return
                
            # Format result
            if result == int(result):
                self.display_text = str(int(result))
            else:
                self.display_text = f"{result:.6f}".rstrip('0').rstrip('.')
                
            self.result = result
            self.operand1 = result
            self.operand2 = None
            self.operation = None
            self.current_input = ""
            self.should_reset_display = True
            
        except Exception as e:
            self.display_text = f"Error: {str(e)}"
            self.reset()
            
    def clear(self):
        """Clear all calculator state"""
        self.reset()
        
    def get_display(self):
        """Get current display text"""
        return self.display_text
        
    def backspace(self):
        """Remove last digit"""
        if self.should_reset_display:
            return
            
        if len(self.current_input) > 1:
            self.current_input = self.current_input[:-1]
            self.display_text = self.current_input
        else:
            self.current_input = ""
            self.display_text = "0"
            
    def add_decimal(self):
        """Add decimal point"""
        if self.should_reset_display:
            self.current_input = "0"
            self.should_reset_display = False
            
        if "." not in self.current_input:
            self.current_input += "."
            self.display_text = self.current_input
            
    def get_state_info(self):
        """Get calculator state for debugging"""
        return {
            "display": self.display_text,
            "current_input": self.current_input,
            "operand1": self.operand1,
            "operand2": self.operand2,
            "operation": self.operation,
            "should_reset": self.should_reset_display
        }