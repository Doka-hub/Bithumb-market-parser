from dataclasses import dataclass

import cloudscraper

import logging

from utils import (
    extract_tokens_by_form,
    save_tokens,
    save_last_page,
    load_last_page
)

from bs4 import BeautifulSoup


logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s:%(name)s:%(message)s"
)


@dataclass
class BithumbMarketParser:
    base_url: str = 'https://feed.bithumb.com'
    start_page: int = 1
    end_page: int = 5

    cookies: dict | None = None
    browser: str = 'chrome'
    delay: int | None = None

    __page_category_id: int = 9  # ID категории страницы для маркета

    def _make_html_url(self, page: int = None):
        if page is None:
            page = self.start_page
        return f'{self.base_url}/notice?category={self.__page_category_id}&page={page}'

    def _make_json_url(self, page: int = None):
        """
        Формирует URL для получения JSON данных
        """
        if page is None:
            page = self.start_page
        return f'{self.base_url}/_next/data/HMaq2yVQy0nQtliwaAqW6/notice.json?category={self.__page_category_id}&page={page}'

    def __post_init__(self):
        '''
        Создает экземпляр парсера для рынка Bithumb
        '''
        self.scraper = cloudscraper.create_scraper(
            browser=self.browser,
            delay=self.delay,
        )

    def html_parse(self):
        """
        Парсит HTML данные с сайта Bithumb
        """
        for page in range(self.start_page, self.end_page + 1):
            url = self._make_html_url(page)
            response = self.scraper.get(url, cookies=self.scraper.cookies)
            last_page = page  # Запоминаем последнюю страницу

            logger.info("GET %s → %s", url, response.status_code)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                notice_list = soup.find(
                    "ul", class_='NoticeContentList_notice-list__i337r')
                notices = notice_list.find_all("li")

                tokens = []
                for notice in notices:
                    token_name = notice.get_text(strip=True)
                    tokens.extend(extract_tokens_by_form(token_name))
                save_tokens(tokens)
                last_page += 1  # если страница успешно спаршена, то нужно уже парсить следующую страницу
                save_last_page(last_page)
            else:
                logger.error("Ошибка при получении данных с %s, %s",
                             url, response.text)
                if response.status_code == 403:
                    break

            save_last_page(last_page)  # Сохраняем последнюю страницу

    def json_parse(self):
        """
        Парсит JSON данные с сайта Bithumb

        """
        for page in range(self.start_page, self.end_page + 1):
            url = self._make_json_url(page)
            response = self.scraper.get(url, cookies=self.scraper.cookies)
            last_page = page  # Запоминаем последнюю страницу

            logger.info("GET %s → %s", url, response.status_code)

            if response.status_code == 200:
                data = response.json()
                items = data.get('pageProps', {}).get('noticeList', [])

                tokens = []
                for item in items:
                    token_name = item.get('title', '')
                    tokens.extend(extract_tokens_by_form(token_name))
                save_tokens(tokens)

                last_page += 1  # если страница успешно спаршена, то нужно уже парсить следующую страницу
                save_last_page(last_page)
            else:
                logger.error("Ошибка при получении данных с %s, %s",
                             url, response.text)
                if response.status_code == 403:
                    break

            save_last_page(last_page)  # Сохраняем последнюю страницу


def main():
    last_page = load_last_page()
    logger.info("Last page loaded: %d", last_page)
    parser = BithumbMarketParser(start_page=last_page, end_page=last_page + 2)
    parser.html_parse()
    # parser.json_parse()


if __name__ == "__main__":
    main()
