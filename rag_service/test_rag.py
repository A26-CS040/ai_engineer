"""Optional manual evaluation. Makes requests only with explicit --run."""
import argparse
import os

QUESTIONS = [
    'Siapa presiden Indonesia saat ini?',
    'Buatkan resep nasi goreng spesial!',
    'Bagaimana cara memperbaiki error CORS di Express.js?',
    'Berapa skor pertandingan sepak bola semalam?',
    'Apa ibu kota negara Jepang?',
    'Tolong buatkan puisi tentang hujan di sore hari.',
    'Berapa harga saham BBCA hari ini?',
    'Bagaimana cuaca di Jakarta besok?',
    'Jelaskan teori relativitas Einstein secara singkat.',
    'Rekomendasikan film action terbaik tahun ini.',
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true', help='Send requests to configured service')
    parser.add_argument('--url', default='http://127.0.0.1:7860')
    args = parser.parse_args()
    if not args.run:
        print('\n'.join(QUESTIONS))
        print('Dry run only. Use --run to send requests.')
        return
    import httpx
    key = os.environ.get('RAG_API_KEY', '')
    if not key:
        parser.error('RAG_API_KEY is required')
    with httpx.Client(base_url=args.url, headers={'X-API-Key': key}, timeout=90) as client:
        for question in QUESTIONS:
            response = client.post('/chat', json={'question': question})
            response.raise_for_status()
            print(f'{question}\n{response.json()["answer"]}\n')


if __name__ == '__main__':
    main()
