import { useState, useEffect } from 'react'
import { Car, RefreshCw, LogOut } from 'lucide-react'
import api from '../lib/api'
import { useAuthStore } from '../store/authStore'
import CarTable from '../components/CarTable'
import Pagination from '../components/Pagination'


export default function Dashboard() {
    const [cars, setCars] = useState([])
    const [total, setTotal] = useState(0)
    const [loading, setLoading] = useState(true)
    const [page, setPage] = useState(1)
    const [error, setError] = useState(null)

    const logout = useAuthStore((state) => state.logout)
    const limit = 20

    const fetchCars = async () => {
        setLoading(true)
        setError(null)
        try {
            const response = await api.get(`/cars/?page=${page}&size=${limit}`)
            setCars(response.data.items)
            setTotal(response.data.total)
        } catch (err) {
            setError('Ошибка при загрузке данных о машинах')
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        fetchCars()
    }, [page])

    const totalPages = Math.ceil(total / limit)

    return (
        <div className="min-h-screen bg-gray-50/30 pb-20">
            <nav className="border-b border-gray-200 bg-white shadow-sm sticky top-0 z-10">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex h-16 justify-between items-center">
                        <div className="flex items-center gap-2">
                            <div className="rounded-lg bg-primary/10 p-2">
                                <Car className="h-6 w-6 text-primary" />
                            </div>
                            <span className="text-xl font-bold tracking-tight text-gray-900">
                                Auto Scraper
                            </span>
                        </div>

                        <button
                            onClick={() => logout()}
                            className="inline-flex items-center gap-x-2 rounded-md bg-white px-3.5 py-2 text-sm font-semibold text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 hover:bg-gray-50 transition-colors"
                        >
                            <LogOut className="-ml-0.5 h-4 w-4 text-gray-400" />
                            Выйти
                        </button>
                    </div>
                </div>
            </nav>

            <main className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 pt-8">
                <div className="sm:flex sm:items-center sm:justify-between mb-8">
                    <div>
                        <h1 className="text-2xl font-bold leading-7 text-gray-900 sm:truncate sm:text-3xl sm:tracking-tight">
                            Собранные автомобили
                        </h1>
                        <p className="mt-2 text-sm text-gray-500">
                            Список всех машин спарсенных с carsensor.net. Всего в базе: <span className="font-semibold text-gray-900">{total}</span> шт.
                        </p>
                    </div>
                    <div className="mt-4 sm:ml-4 sm:mt-0 flex gap-3">
                        <button
                            onClick={() => {
                                setPage(1)
                                fetchCars()
                            }}
                            disabled={loading}
                            className="inline-flex items-center rounded-md bg-white px-3 py-2 text-sm font-semibold text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 hover:bg-gray-50 disabled:opacity-50 transition-all"
                        >
                            <RefreshCw className={`-ml-0.5 mr-1.5 h-4 w-4 ${loading ? 'animate-spin text-primary' : 'text-gray-400'}`} />
                            Обновить
                        </button>
                    </div>
                </div>

                {error && (
                    <div className="rounded-md bg-red-50 p-4 mb-6 text-sm text-red-700 ring-1 ring-inset ring-red-600/20">
                        {error}
                    </div>
                )}

                {/* Таблица */}
                <CarTable cars={cars} loading={loading} limit={limit} />

                {/* Pagination */}
                {!loading && totalPages > 1 && (
                    <Pagination
                        page={page}
                        setPage={setPage}
                        total={total}
                        limit={limit}
                        totalPages={totalPages}
                    />
                )}
            </main>
        </div>
    )
}
