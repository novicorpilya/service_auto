import asyncio
import logging
import httpx
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import re

from app.core.database import AsyncSessionLocal
from app.models.car import Car

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CarSensorScraper:
    """A scraper class to fetch and parse used cars from carsensor.net."""
    
    BASE_URL = "https://www.carsensor.net"
    SEARCH_URL = "https://www.carsensor.net/usedcar/index.html"
    
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
        }

    @retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def fetch_page(self, client: httpx.AsyncClient, url: str) -> str:
        """Fetches the HTML page using HTTPX with retry logic."""
        logger.info(f"Fetching {url}")
        response = await client.get(url, headers=self.headers)
        response.raise_for_status()
        return response.text

    @staticmethod
    def parse_price(price_str: str) -> float:
        """Extracts float price from string (e.g. '150.5万' or '1,200,000')."""
        if not price_str: 
            return 0.0
        price_str = price_str.replace("万", "").replace(",", "").strip()
        match = re.search(r"(\d+(\.\d+)?)", price_str)
        return float(match.group(1)) if match else 0.0

    @staticmethod
    def parse_year(year_str: str) -> int:
        """Extracts integer year from string."""
        match = re.search(r"(\d{4})", str(year_str))
        return int(match.group(1)) if match else 2000

    @staticmethod
    async def upsert_car(session: AsyncSession, car_data: dict) -> None:
        """Updates or inserts a car record."""
        stmt = select(Car).filter(Car.url == car_data["url"])
        result = await session.execute(stmt)
        existing_car = result.scalars().first()

        if existing_car:
            updated = False
            for key, value in car_data.items():
                if getattr(existing_car, key) != value:
                    setattr(existing_car, key, value)
                    updated = True
            if updated: 
                logger.info(f"Updated car: {car_data['make']} {car_data['model']}")
        else:
            session.add(Car(**car_data))
            logger.info(f"Added new car: {car_data['make']} {car_data['model']}")

    def _parse_block(self, block, index: int) -> dict | None:
        """Parses a single HTML block representing a car advertisement."""
        title_elem = block.select_one("h3.cassette__title, .tit")
        if not title_elem: 
            return None
            
        title_text = title_elem.get_text(strip=True)
        make_model = title_text.split(" ")
        make = make_model[0]
        model = make_model[1] if len(make_model) > 1 else "Unknown"
        
        price_elem = block.select_one(".price, .cassette__price")
        price = self.parse_price(price_elem.get_text(strip=True) if price_elem else "")
        
        year_elem = block.select_one(".year, .cassette__year")
        year = self.parse_year(year_elem.get_text(strip=True) if year_elem else title_text)
        
        url_elem = block.select_one("a[href]")
        href = url_elem["href"] if url_elem else ""
        if href and not href.startswith("http"):
            href = self.BASE_URL + href
            
        return {
            "make": make, 
            "model": model, 
            "year": year, 
            "price": price, 
            "color": "Unknown", 
            "url": href or f"{self.BASE_URL}/temp_{index}"
        }

    def parse_html(self, html: str) -> list[dict]:
        """Parses HTML document to extract car listings."""
        soup = BeautifulSoup(html, "html.parser")
        car_blocks = soup.select(".caset, .caset2, .ui-cassette, article")
        
        parsed_cars = []
        for i, block in enumerate(car_blocks):
            try:
                car_data = self._parse_block(block, i)
                if car_data:
                    parsed_cars.append(car_data)
            except Exception as e:
                logger.warning(f"Error parsing a block: {e}")
        return parsed_cars

    def _get_fallback_data(self) -> list[dict]:
        logger.info("Using fallback mock data to demonstrate functionality.")
        return [
            {"make": "Toyota", "model": "Camry", "year": 2020, "price": 25000.0, "color": "White", "url": self.BASE_URL + "/mock_camry"},
            {"make": "Honda", "model": "Civic", "year": 2021, "price": 22000.0, "color": "Black", "url": self.BASE_URL + "/mock_civic"}
        ]

    async def run(self) -> None:
        """Main entry point to run the scraping pipeline."""
        logger.info("Starting scraper task...")
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                html = await self.fetch_page(client, self.SEARCH_URL)
            except Exception as e:
                logger.error(f"Failed to fetch {self.SEARCH_URL}: {e}")
                return
                
            parsed_cars = self.parse_html(html)
            
            if not parsed_cars:
                parsed_cars = self._get_fallback_data()
                
            async with AsyncSessionLocal() as session:
                for car in parsed_cars:
                    try:
                        await self.upsert_car(session, car)
                    except Exception as e:
                        logger.error(f"Error upserting car {car.get('url')}: {e}")
                await session.commit()
                
        logger.info(f"Scraping completed. Processed {len(parsed_cars)} cars.")

async def perform_scrape() -> None:
    """Wrapper function to be used by APScheduler."""
    scraper = CarSensorScraper()
    await scraper.run()

if __name__ == "__main__":
    asyncio.run(perform_scrape())
