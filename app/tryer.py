from flask import Flask , render_template , request , session , url_for
import requests

app = Flask(__name__)


def get_weather_by_coords(lat, lon):
    weather_url = f'https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric&lang=en'
    data = requests.get(weather_url).json()
    return data


def get_weather_by_city(city):
    url = 'https://api.openweathermap.org/data/2.5/weather'
    parameters = {
        'q': city,
        'appid': '3d874db9fd94effb796319542611303a',
        'lang': 'en',
        'units': 'metric'
    }
    data = requests.request('GEt', url, params=parameters).json()
    return data



@app.route('/')
def home():
    return render_template('tryer.html')

@app.route('/get-location', methods=['GET','POST'])
def locate():
    location_data = request.json

    # Store location data in session
    session['location_data'] = location_data

    # redirect to weather page which will use the session data
    return '', 204 # no content response

@app.route('/weather')
def show_weather():
    #if 'location_data' not in session
        # redirect to a default search page
    location = session['location_data']
    # get weather data based on location method
    if location.get('method') == 'geolocation':
        weather_data = get_weather_by_coords(location['lat'] , location['lon'])
    else:
        weather_data = get_weather_by_city(location.get('city'))

    return render_template('file', location=location, weather=weather_data)

if __name__ == '__main__':
    app.run(debug=True)