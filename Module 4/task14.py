from django.http import HttpResponse, JsonResponse
from django.shortcuts import render

def product_list(request):
    products = ['Widget', 'Gadget', 'Tool']
    format_type = request.GET.get('format', 'html')

    if format_type == 'json':
        return JsonResponse({
            'status': 'success',
            'data': products
        })
    else:
        html_content = """
        <html>
            <body>
                <h1>Products</h1>
                <ul>
        """

        for product in products:
            html_content += f"<li>{product}</li>"

        html_content += """
                </ul>
            </body>
        </html>
        """

        return HttpResponse(html_content)
