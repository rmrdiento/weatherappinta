from django.shortcuts import render, redirect
import requests
from django.conf import settings
from django.contrib import messages


def index(request):
    if 'cities' not in request.session:
        request.session['cities'] = []

    weather_data = []

    if request.method == 'POST':
        if 'city' in request.POST:
            city_name = request.POST.get('city', '').strip()

            if city_name:
                url = f"http://api.openweathermap.org/data/2.5/weather?q={city_name}&units=metric&appid={settings.OPENWEATHER_API_KEY}"

                try:
                    response = requests.get(url)
                    data = response.json()

                    if response.status_code == 200:
                        if city_name not in request.session['cities']:
                            request.session['cities'].append(city_name)
                            request.session.modified = True
                    else:
                        messages.error(request, 'City not found')

                except Exception as e:
                    messages.error(request, f'Error: {str(e)}')
        elif 'delete_city' in request.POST:
            city_to_delete = request.POST.get('delete_city')
            if city_to_delete in request.session['cities']:
                request.session['cities'].remove(city_to_delete)
                request.session.modified = True

    for city in request.session.get('cities', []):
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&units=metric&appid={settings.OPENWEATHER_API_KEY}"
        try:
            response = requests.get(url)
            data = response.json()

            if response.status_code == 200:
                weather_data.append({
                    'city': data['name'],
                    'temperature': round(data['main']['temp']),
                    'description': data['weather'][0]['description'].capitalize(),
                    'icon': data['weather'][0]['icon'],
                    'humidity': data['main']['humidity'],
                    'wind': data['wind']['speed']
                })
        except:
            continue

    return render(request, 'weather/weather.html', {
        'weather_data': weather_data
    })

def delete_city(request, city_name):
    City.objects.filter(name=city_name).delete()
    return redirect('home')