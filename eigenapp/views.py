from django.shortcuts import render
from django.http import JsonResponse
from .logic import analyze_eigen
import json

def index(request):
    """Main view for the eigenvalue calculator"""
    if request.method == "POST":
        try:
            # Get matrix size
            size = int(request.POST.get("size", 2))
            
            # Parse matrix from form
            matrix = []
            for i in range(size):
                row = []
                for j in range(size):
                    value = float(request.POST.get(f"matrix_{i}_{j}", 0))
                    row.append(value)
                matrix.append(row)
            
            # Parse user's eigenvalues
            eigenvalues_str = request.POST.get("eigenvalues", "")
            user_eigenvalues = []
            if eigenvalues_str.strip():
                for val in eigenvalues_str.split(","):
                    val = val.strip()
                    if val:
                        # Handle complex numbers if needed
                        try:
                            user_eigenvalues.append(float(val))
                        except ValueError:
                            # Try parsing as complex
                            user_eigenvalues.append(complex(val.replace('i', 'j')))
            
            # Parse user's eigenvectors
            user_eigenvectors = []
            for i in range(size):
                eigenvector_str = request.POST.get(f"eigenvector_{i}", "")
                if eigenvector_str.strip():
                    vector = [float(v.strip()) for v in eigenvector_str.split(",") if v.strip()]
                    if len(vector) == size:
                        user_eigenvectors.append(vector)
            
            # Analyze the answers
            result = analyze_eigen(matrix, user_eigenvalues, user_eigenvectors)
            result["matrix"] = matrix
            result["size"] = size
            result["user_eigenvalues"] = [str(v) for v in user_eigenvalues]
            result["user_eigenvectors"] = user_eigenvectors
            
            return render(request, "eigenapp/index.html", {"result": result, "size": size})
        
        except Exception as e:
            error_message = f"Error processing your input: {str(e)}"
            return render(request, "eigenapp/index.html", {"error": error_message})
    
    # GET request - show initial form
    return render(request, "eigenapp/index.html", {"size": 2})

