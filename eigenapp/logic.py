import numpy as np
from sympy import Matrix, symbols, solve, det, simplify, latex
from decimal import Decimal, ROUND_HALF_UP

def analyze_eigen(matrix, user_values, user_vectors):
    """
    Analyze user's eigenvalue and eigenvector answers with detailed feedback
    """
    A = Matrix(matrix)
    n = len(matrix)
    
    # Get correct eigenvalues and eigenvectors
    eigenvals_dict = A.eigenvals()
    eigenvects_data = A.eigenvects()
    
    # Extract true eigenvalues (with multiplicity)
    true_eigenvalues = []
    for eigenval, multiplicity in eigenvals_dict.items():
        for _ in range(multiplicity):
            true_eigenvalues.append(complex(eigenval))
    
    # Sort for comparison
    true_eigenvalues_sorted = sorted(true_eigenvalues, key=lambda x: (x.real, x.imag))
    
    response = {
        "correct": True, 
        "mistakes": [], 
        "hints": [],
        "steps": [],
        "true_eigenvalues": [format_complex(ev) for ev in true_eigenvalues_sorted],
        "true_eigenvectors": []
    }
    
    # Check eigenvalues
    eigenvalue_correct = check_eigenvalues(user_values, true_eigenvalues_sorted, response)
    
    # Check eigenvectors
    if user_vectors:
        eigenvector_correct = check_eigenvectors(A, user_vectors, user_values, response)
    else:
        eigenvector_correct = False
        response["mistakes"].append("No eigenvectors provided!")
    
    # Generate step-by-step solution
    generate_steps(A, eigenvects_data, response)
    
    # Generate hints if answer is wrong
    if not response["correct"]:
        generate_hints(A, eigenvalue_correct, eigenvector_correct, response)
    
    return response


def format_complex(num):
    """Format complex number for display"""
    if abs(num.imag) < 1e-10:
        return round(num.real, 4)
    elif abs(num.real) < 1e-10:
        return f"{round(num.imag, 4)}i"
    else:
        sign = "+" if num.imag >= 0 else ""
        return f"{round(num.real, 4)}{sign}{round(num.imag, 4)}i"


def check_eigenvalues(user_values, true_values, response):
    """Check if user's eigenvalues are correct"""
    if not user_values or len(user_values) == 0:
        response["correct"] = False
        response["mistakes"].append("❌ No eigenvalues provided!")
        return False
    
    # Convert user values to complex
    try:
        user_complex = [complex(v) if isinstance(v, (int, float)) else v for v in user_values]
    except:
        response["correct"] = False
        response["mistakes"].append("❌ Invalid eigenvalue format!")
        return False
    
    user_sorted = sorted(user_complex, key=lambda x: (x.real, x.imag))
    
    # Check count
    if len(user_sorted) != len(true_values):
        response["correct"] = False
        response["mistakes"].append(f"❌ Wrong number of eigenvalues! You provided {len(user_sorted)}, but there should be {len(true_values)}.")
        return False
    
    # Check values with tolerance
    all_correct = True
    for i, (user_val, true_val) in enumerate(zip(user_sorted, true_values)):
        if not complex_close(user_val, true_val):
            response["correct"] = False
            response["mistakes"].append(f"❌ Eigenvalue λ_{i+1} = {format_complex(user_val)} is incorrect!")
            all_correct = False
    
    if all_correct:
        response["mistakes"].append("✅ All eigenvalues are correct!")
    
    return all_correct


def check_eigenvectors(A, user_vectors, user_eigenvalues, response):
    """Check if user's eigenvectors are correct"""
    all_correct = True
    
    for i, vec in enumerate(user_vectors):
        if not vec or all(abs(v) < 1e-10 for v in vec):
            response["correct"] = False
            response["mistakes"].append(f"❌ Eigenvector {i+1} is a zero vector!")
            all_correct = False
            continue
        
        if i >= len(user_eigenvalues):
            response["correct"] = False
            response["mistakes"].append(f"❌ Eigenvector {i+1} has no corresponding eigenvalue!")
            all_correct = False
            continue
        
        v = Matrix(vec)
        eigenval = user_eigenvalues[i]
        
        # Check if Av = λv
        Av = A * v
        lv = eigenval * v
        
        # Calculate difference
        diff = Av - lv
        max_diff = max(abs(complex(x)) for x in diff)
        
        if max_diff > 0.01:
            response["correct"] = False
            response["mistakes"].append(
                f"❌ Vector v_{i+1} = {vec} is NOT an eigenvector for λ = {eigenval}!"
            )
            response["mistakes"].append(
                f"   A·v = {[float(x) for x in Av]}, but λ·v = {[float(x) for x in lv]}"
            )
            all_correct = False
        else:
            response["mistakes"].append(f"✅ Eigenvector v_{i+1} is correct for λ = {eigenval}!")
    
    return all_correct


def complex_close(a, b, tol=0.01):
    """Check if two complex numbers are close"""
    return abs(a.real - b.real) < tol and abs(a.imag - b.imag) < tol


def generate_steps(A, eigenvects_data, response):
    """Generate step-by-step solution"""
    n = A.shape[0]
    lam = symbols('lambda')
    
    # Step 1: Characteristic equation
    I = Matrix.eye(n)
    char_matrix = A - lam * I
    char_poly = det(char_matrix)
    char_poly_simplified = simplify(char_poly)
    
    response["steps"].append({
        "title": "Step 1: Find the Characteristic Equation",
        "content": f"To find eigenvalues, solve det(A - λI) = 0",
        "detail": f"det(A - λI) = {char_poly_simplified} = 0"
    })
    
    # Step 2: Solve for eigenvalues
    eigenvalues = [ev for ev, mult in A.eigenvals().items()]
    response["steps"].append({
        "title": "Step 2: Solve for Eigenvalues",
        "content": "Solve the characteristic equation to find λ",
        "detail": f"Eigenvalues: λ = {', '.join([str(format_complex(complex(ev))) for ev in eigenvalues])}"
    })
    
    # Step 3: Find eigenvectors
    for i, (eigenval, multiplicity, eigenvects) in enumerate(eigenvects_data):
        response["steps"].append({
            "title": f"Step 3.{i+1}: Find Eigenvector for λ = {format_complex(complex(eigenval))}",
            "content": f"Solve (A - λI)v = 0",
            "detail": f"Eigenvector(s): {[[float(x) for x in vec] for vec in eigenvects]}"
        })
        response["true_eigenvectors"].append({
            "eigenvalue": format_complex(complex(eigenval)),
            "vectors": [[float(x) for x in vec] for vec in eigenvects]
        })
    
    # Step 4: Verification
    response["steps"].append({
        "title": "Step 4: Verify",
        "content": "Check that A·v = λ·v for each eigenvector",
        "detail": "Each eigenvector must satisfy the equation A·v = λ·v"
    })


def generate_hints(A, eigenvalue_correct, eigenvector_correct, response):
    """Generate helpful hints based on mistakes"""
    if not eigenvalue_correct:
        response["hints"].append({
            "title": "💡 Hint for Eigenvalues",
            "content": "Remember: det(A - λI) = 0 gives you the characteristic polynomial. Solve this polynomial to find all eigenvalues.",
            "tip": "For a 2×2 matrix [[a,b],[c,d]], the characteristic equation is λ² - (a+d)λ + (ad-bc) = 0"
        })
    
    if not eigenvector_correct:
        response["hints"].append({
            "title": "💡 Hint for Eigenvectors",
            "content": "For each eigenvalue λ, solve the system (A - λI)v = 0 to find the eigenvector v.",
            "tip": "The eigenvector should satisfy A·v = λ·v. Always verify your answer!"
        })
