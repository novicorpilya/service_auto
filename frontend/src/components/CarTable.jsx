import { Car, FileSpreadsheet, ExternalLink } from 'lucide-react'

export default function CarTable({ cars, loading, limit }) {
    return (
        <div className="bg-white rounded-xl shadow-sm ring-1 ring-gray-900/5 overflow-hidden">
            <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50/50">
                        <tr>
                            <th scope="col" className="py-3.5 pl-4 pr-3 text-left text-sm font-semibold text-gray-900 sm:pl-6">Модель</th>
                            <th scope="col" className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Год выпуска</th>
                            <th scope="col" className="px-3 py-3.5 text-left text-sm font-semibold text-gray-900">Цвет</th>
                            <th scope="col" className="px-3 py-3.5 text-right text-sm font-semibold text-gray-900">Цена</th>
                            <th scope="col" className="relative py-3.5 pl-3 pr-4 sm:pr-6 whitespace-nowrap w-24">
                                <span className="sr-only">Ссылка</span>
                            </th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                        {loading ? (
                            [...Array(limit)].map((_, i) => (
                                <tr key={`skeleton-${i}`} className="animate-pulse">
                                    <td className="whitespace-nowrap py-4 pl-4 pr-3 sm:pl-6">
                                        <div className="flex items-center gap-3">
                                            <div className="h-10 w-10 bg-gray-200 rounded-lg"></div>
                                            <div className="h-4 w-24 bg-gray-200 rounded"></div>
                                        </div>
                                    </td>
                                    <td className="whitespace-nowrap px-3 py-4"><div className="h-4 w-12 bg-gray-200 rounded"></div></td>
                                    <td className="whitespace-nowrap px-3 py-4"><div className="h-4 w-16 bg-gray-200 rounded"></div></td>
                                    <td className="whitespace-nowrap px-3 py-4 text-right"><div className="h-4 w-20 bg-gray-200 rounded ml-auto"></div></td>
                                    <td className="whitespace-nowrap py-4 pl-3 pr-4 sm:pr-6"></td>
                                </tr>
                            ))
                        ) : cars.length === 0 ? (
                            <tr>
                                <td colSpan="5" className="py-10 text-center text-sm text-gray-500">
                                    <FileSpreadsheet className="mx-auto h-12 w-12 text-gray-300 mb-3" />
                                    Данных пока нет. Ожидайте работу парсера.
                                </td>
                            </tr>
                        ) : (
                            cars.map((car) => (
                                <tr key={car.id} className="hover:bg-gray-50/50 transition-colors">
                                    <td className="whitespace-nowrap py-4 pl-4 pr-3 sm:pl-6">
                                        <div className="flex items-center">
                                            <div className="h-10 w-10 flex-shrink-0 rounded-lg bg-gray-100 flex items-center justify-center border border-gray-200/60">
                                                <Car className="h-5 w-5 text-gray-400" />
                                            </div>
                                            <div className="ml-4">
                                                <div className="font-semibold text-gray-900">{car.make}</div>
                                                <div className="mt-0.5 text-sm text-gray-500">{car.model}</div>
                                            </div>
                                        </div>
                                    </td>
                                    <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-600">
                                        <div className="inline-flex items-center rounded-md bg-gray-50 px-2 py-1 text-xs font-medium text-gray-600 ring-1 ring-inset ring-gray-500/10">
                                            {car.year} г.
                                        </div>
                                    </td>
                                    <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-600">
                                        {car.color !== 'Unknown' ? car.color : '—'}
                                    </td>
                                    <td className="whitespace-nowrap px-3 py-4 text-sm text-right font-medium text-gray-900">
                                        {new Intl.NumberFormat('ru-RU').format(car.price)} ¥
                                    </td>
                                    <td className="relative whitespace-nowrap py-4 pl-3 pr-4 text-right text-sm font-medium sm:pr-6">
                                        <a
                                            href={car.url}
                                            target="_blank"
                                            rel="noreferrer"
                                            className="inline-flex items-center gap-1.5 text-primary hover:text-primary/80 transition-colors"
                                        >
                                            <span className="hidden sm:inline">Открыть</span>
                                            <ExternalLink className="h-4 w-4" />
                                        </a>
                                    </td>
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    )
}
