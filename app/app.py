from flask import Flask, request , render_template , session , redirect , url_for
import requests
from dotenv import load_dotenv
import os
from meteostat import Point, Daily
from datetime import datetime
import matplotlib.pyplot as plt
from io import BytesIO
import base64

app = Flask(__name__)

load_dotenv()

api_key = os.getenv('OPEN_WEATHER_KEY')
weather_api_key = os.getenv('WEATHERAPI_KEY')

def get_weather_by_coords(lat, lon):
    weather_url = f'https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric&lang=en'
    data = requests.get(weather_url).json()

    base_url = f'http://api.weatherapi.com/v1/forecast.json?key={weather_api_key}&q={lat},{lon}&days=1'
    response_data =requests.get(base_url).json()
    response = response_data['forecast']['forecastday']

    days_url = f'http://api.weatherapi.com/v1/forecast.json?key={weather_api_key}&q={lat},{lon}&days=5'
    days_data = requests.get(days_url).json()
    days = days_data['forecast']['forecastday']

    return data , response , days


def get_weather_by_city(city):
    url = 'https://api.openweathermap.org/data/2.5/weather'
    parameters = {
        'q': city,
        'appid': api_key,
        'lang': 'en',
        'units': 'metric'
    }
    data = requests.request('GET', url, params=parameters).json()

    base_url = ' http://api.weatherapi.com/v1/forecast.json'
    second_parameters = {
        'key': weather_api_key,
        'q': city,
        'days': 1,
        'aqi': 'no',
        'alerts': 'no'
    }
    second_data = requests.request('GET', base_url, params=second_parameters).json()
    response = second_data['forecast']['forecastday']

    # for days
    days_parameters = {
        'key': weather_api_key,
        'q': city,
        'days': 5,
        'aqi': 'no',
        'alerts': 'no'
    }
    days_data = requests.request('GET', base_url, params=days_parameters).json()
    days = days_data['forecast']['forecastday']

    return data , response , days

def create_plot(data):
    #create plot
    plt.figure(figsize=(10,5))
    plt.plot(data.index, data['tavg'], label='Average Temperature')
    plt.plot(data.index, data['tmin'], label='Minimum Temperature')
    plt.plot(data.index, data['tmax'], label='Maximum Temperature')

    plt.title('Temperature Trends (January 2025)')
    plt.xlabel('Date')
    plt.ylabel('Temperature (°C)')
    plt.legend()
    plt.grid(True)

    # save plot to a BytesIO object
    img = BytesIO()
    plt.savefig(img,format='png')
    img.seek(0)
    plt.close()

    # Ecode plot to base64 for HTML
    plot_url = base64.b64encode(img.getvalue()).decode('utf8')
    return plot_url


@app.route('/')
def index():
    return render_template('index.html', weather='')

@app.route('/get-location', methods=['GET','POST'])
def locate():
    location_data = request.json

    # Store location data in session
    session['location_data'] = location_data

    # redirect to weather page which will use the session data
    return '', 204 # no content response

@app.route('/weather')
def show_weather():
    if 'location_data' not in session:
        return redirect(url_for('default_location'))
    location = session['location_data']
    # get weather data based on location method
    if location.get('method') == 'geolocation':
        weather_data = get_weather_by_coords(location['lat'] , location['lon'])
    else:
        weather_data = get_weather_by_city(location.get('city'))

    data = weather_data[0]
    response = weather_data[1]
    days = weather_data[2]

    return render_template('search.html', weather=data, weather2=response, days=days , plot_url='')

@app.route('/default_location' , methods=['GET' , 'POST'])
def default_location():
    return render_template('default.html')

@app.route('/search', methods=['GET', 'POST'])
def search():
    location = ''
    if request.method == 'POST':
        location = request.form['item']
    # for open weathermap
    url = 'https://api.openweathermap.org/data/2.5/weather'
    parameters = {
        'q': location,
        'appid': api_key,
        'lang': 'en',
        'units': 'metric'
    }
    data = requests.request('GET', url, params=parameters).json()
    print(data)
    # for weather api
    base_url = ' http://api.weatherapi.com/v1/forecast.json'
    second_parameters = {
        'key': weather_api_key,
        'q': location,
        'days': 1,
        'aqi': 'no',
        'alerts': 'no'
    }
    second_data = requests.request('GET', base_url, params=second_parameters).json()
    response = second_data['forecast']['forecastday']

    # for days
    days_parameters = {
        'key': weather_api_key,
        'q': location,
        'days': 5,
        'aqi': 'no',
        'alerts': 'no'
    }
    days_data = requests.request('GET', base_url, params=days_parameters).json()
    days = days_data['forecast']['forecastday']

    # for the graph
    start = datetime(2025, 1, 1)
    end = datetime(2025 , 12, 31)
    vancouver = Point(data["coord"]["lat"] , data["coord"]["lon"])
    graph = Daily(vancouver, start, end)
    graph = graph.fetch()
    plot_url = create_plot(graph)

    return render_template('search.html', weather=data, weather2=response, days=days , location=location , plot_url=plot_url)

@app.route('/search/<string:location>')
def direct(location):

    # for open weathermap
    url = 'https://api.openweathermap.org/data/2.5/weather'
    parameters = {
        'q': location,
        'appid': api_key,
        'lang': 'en',
        'units': 'metric'
    }
    data = requests.request('GEt', url, params=parameters).json()
    print(data)
    # for weather api
    base_url = ' http://api.weatherapi.com/v1/forecast.json'
    second_parameters = {
        'key': weather_api_key,
        'q': location,
        'days': 1,
        'aqi': 'no',
        'alerts': 'no'
    }
    second_data = requests.request('GET', base_url, params=second_parameters).json()
    response = second_data['forecast']['forecastday']

    # for days
    days_parameters = {
        'key': weather_api_key,
        'q': location,
        'days': 5,
        'aqi': 'no',
        'alerts': 'no'
    }
    days_data = requests.request('GET', base_url, params=days_parameters).json()
    days = days_data['forecast']['forecastday']

    return render_template('search.html', weather=data, weather2=response, days=days, location=location)


if __name__ == '__main__':
    app.run(debug=True)