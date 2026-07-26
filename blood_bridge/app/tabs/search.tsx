import { useEffect, useMemo, useState } from 'react';
import {
    View,
    Text,
    TextInput,
    TouchableOpacity,
    ScrollView,
    StatusBar,
    ActivityIndicator,
    Platform,
    Linking,
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { FontAwesome5 } from '@expo/vector-icons';
import * as Location from 'expo-location';

const API_BASE_URL =
    process.env.EXPO_PUBLIC_API_URL ??
    (Platform.OS === 'android' ? 'http://192.168.0.184:8000/api' : 'http://127.0.0.1:8000/api');

const BLOOD_GROUPS = ['Any', 'O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'];

type NearbyDonor = {
    id: number;
    user_email: string;
    first_name: string;
    last_name: string;
    phone_number: string | null;
    blood_group: string | null;
    latitude: number | null;
    longitude: number | null;
    address: string | null;
    city: string | null;
    is_available: boolean;
    is_verified: boolean;
    rating: number;
    total_donations: number;
    last_donation_date: string | null;
    distance_km: number;
};

type NearbyDonorsResponse = {
    count: number;
    search_params: {
        latitude: number;
        longitude: number;
        radius_km: number;
        blood_type: string | null;
    };
    donors: NearbyDonor[];
};

const formatDistance = (distanceKm: number) => {
    if (distanceKm < 1) {
        return `${Math.round(distanceKm * 1000)} m away`;
    }
    return `${distanceKm.toFixed(1)} km away`;
};

const getMarkerColor = (donor: NearbyDonor) => {
    if (!donor.is_available) {
        return '#9CA3AF';
    }
    if (donor.is_verified) {
        return '#16A34A';
    }
    return '#DC2626';
};

const buildMapPoints = (userLatitude: number, userLongitude: number, donors: NearbyDonor[]) => {
    const points = donors
        .filter((donor) => typeof donor.latitude === 'number' && typeof donor.longitude === 'number')
        .map((donor) => ({
            id: donor.id,
            latitude: donor.latitude as number,
            longitude: donor.longitude as number,
            donor,
        }));

    const positions = [{ latitude: userLatitude, longitude: userLongitude }, ...points];
    const maxDelta = positions.reduce((max, point) => {
        const latDelta = Math.abs(point.latitude - userLatitude);
        const lonDelta = Math.abs(point.longitude - userLongitude);
        return Math.max(max, latDelta, lonDelta);
    }, 0.01);

    return points.map((point) => {
        const x = 50 + ((point.longitude - userLongitude) / (maxDelta * 2.2)) * 38;
        const y = 50 - ((point.latitude - userLatitude) / (maxDelta * 2.2)) * 38;
        return {
            ...point,
            x: Math.min(90, Math.max(10, x)),
            y: Math.min(90, Math.max(10, y)),
        };
    });
};

function MapPreview({
    userLatitude,
    userLongitude,
    donors,
    onOpenDirections,
}: {
    userLatitude: number;
    userLongitude: number;
    donors: NearbyDonor[];
    onOpenDirections: (donor: NearbyDonor) => void;
}) {
    const markers = useMemo(
        () => buildMapPoints(userLatitude, userLongitude, donors),
        [userLatitude, userLongitude, donors]
    );

    return (
        <View className="bg-white rounded-[28px] border border-gray-100 p-4 shadow-sm">
            <View className="flex-row items-center justify-between mb-3">
                <View>
                    <Text className="text-base font-semibold text-gray-900">Nearby map</Text>
                    <Text className="text-xs text-gray-500 mt-0.5">You are centered on the search point</Text>
                </View>
                <View className="px-3 py-1 rounded-full bg-red-50 flex-row items-center gap-2">
                    <View className="w-2.5 h-2.5 rounded-full bg-red-600" />
                    <Text className="text-[11px] font-semibold text-red-700">Live search</Text>
                </View>
            </View>

            <View className="h-64 rounded-3xl bg-[#F8F5F1] overflow-hidden border border-[#E8DDD8]">
                <View className="absolute inset-0 opacity-70">
                    <View className="absolute left-0 right-0 top-1/2 h-px bg-[#E7D7D0]" />
                    <View className="absolute top-0 bottom-0 left-1/2 w-px bg-[#E7D7D0]" />
                    <View className="absolute left-6 right-6 top-8 bottom-8 border border-dashed border-[#E7D7D0] rounded-[20px]" />
                </View>

                <View className="absolute inset-0">
                    <View
                        className="absolute left-[46%] top-[46%] w-3 h-3 rounded-full bg-[#A32D2D] border-4 border-white"
                        style={{ transform: [{ translateX: -6 }, { translateY: -6 }] }}
                    />
                    <View
                        className="absolute left-[46%] top-[46%] border border-[#A32D2D] rounded-full"
                        style={{ width: 120, height: 120, marginLeft: -60, marginTop: -60, opacity: 0.18 }}
                    />

                    {markers.map((marker) => (
                        <TouchableOpacity
                            key={marker.id}
                            onPress={() => onOpenDirections(marker.donor)}
                            activeOpacity={0.85}
                            className="absolute items-center"
                            style={{ left: `${marker.x}%`, top: `${marker.y}%`, transform: [{ translateX: -14 }, { translateY: -14 }] }}
                        >
                            <View
                                className="w-7 h-7 rounded-full items-center justify-center border-2 border-white shadow-sm"
                                style={{ backgroundColor: getMarkerColor(marker.donor) }}
                            >
                                <FontAwesome5 name="tint" size={10} color="#fff" solid />
                            </View>
                            <View className="mt-1 px-2 py-0.5 rounded-full bg-white/90">
                                <Text className="text-[10px] font-semibold text-gray-700" numberOfLines={1}>
                                    {marker.donor.blood_group ?? 'Donor'}
                                </Text>
                            </View>
                        </TouchableOpacity>
                    ))}
                </View>
            </View>

            <View className="flex-row items-center justify-between mt-3">
                <View className="flex-row items-center gap-2">
                    <View className="w-2.5 h-2.5 rounded-full bg-red-600" />
                    <Text className="text-xs text-gray-600">You</Text>
                </View>
                <View className="flex-row items-center gap-2">
                    <View className="w-2.5 h-2.5 rounded-full bg-green-600" />
                    <Text className="text-xs text-gray-600">Verified donor</Text>
                </View>
                <View className="flex-row items-center gap-2">
                    <View className="w-2.5 h-2.5 rounded-full bg-gray-400" />
                    <Text className="text-xs text-gray-600">Busy/offline</Text>
                </View>
            </View>
        </View>
    );
}

export default function SearchScreen() {
    const [latitude, setLatitude] = useState('');
    const [longitude, setLongitude] = useState('');
    const [radiusKm, setRadiusKm] = useState('10');
    const [bloodType, setBloodType] = useState('Any');
    const [donors, setDonors] = useState<NearbyDonor[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [searchError, setSearchError] = useState('');
    const [searchSummary, setSearchSummary] = useState<NearbyDonorsResponse['search_params'] | null>(null);

    useEffect(() => {
        const loadSavedSearch = async () => {
            try {
                const raw = await AsyncStorage.getItem('donor_search_location');
                if (!raw) {
                    return;
                }
                const saved = JSON.parse(raw) as { latitude?: string; longitude?: string; radiusKm?: string; bloodType?: string };
                if (saved.latitude) {
                    setLatitude(saved.latitude);
                }
                if (saved.longitude) {
                    setLongitude(saved.longitude);
                }
                if (saved.radiusKm) {
                    setRadiusKm(saved.radiusKm);
                }
                if (saved.bloodType) {
                    setBloodType(saved.bloodType);
                }
            } catch (error) {
                console.warn('Failed to load saved search', error);
            }
        };

        loadSavedSearch();
    }, []);

    const refreshAccessToken = async () => {
        const refreshToken = await AsyncStorage.getItem('auth_refresh_token');
        if (!refreshToken) {
            return null;
        }

        const response = await fetch(`${API_BASE_URL}/auth/refresh/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ refresh: refreshToken }),
        });

        if (!response.ok) {
            await AsyncStorage.multiRemove(['auth_access_token', 'auth_refresh_token', 'auth_user']);
            return null;
        }

        const data = await response.json();
        if (typeof data?.access !== 'string') {
            return null;
        }

        await AsyncStorage.setItem('auth_access_token', data.access);
        return data.access;
    };

    const buildAuthHeaders = (token: string | null, headersInit?: HeadersInit) => {
        const headers = new Headers(headersInit);
        headers.set('Content-Type', 'application/json');
        if (token) {
            headers.set('Authorization', `Bearer ${token}`);
        } else {
            headers.delete('Authorization');
        }
        return headers;
    };

    const fetchWithAuth = async (endpoint: string) => {
        const token = await AsyncStorage.getItem('auth_access_token');
        const firstResponse = await fetch(`${API_BASE_URL}${endpoint}`, {
            headers: buildAuthHeaders(token),
        });

        if (firstResponse.status !== 401) {
            return firstResponse;
        }

        const nextToken = await refreshAccessToken();
        if (!nextToken) {
            return firstResponse;
        }

        return fetch(`${API_BASE_URL}${endpoint}`, {
            headers: buildAuthHeaders(nextToken),
        });
    };

    const handleUseCurrentLocation = async () => {
        setSearchError('');
        try {
            const { status } = await Location.requestForegroundPermissionsAsync();
            if (status !== 'granted') {
                setSearchError('Location permission is required. Enter latitude and longitude manually if you prefer.');
                return;
            }

            const position = await Location.getCurrentPositionAsync({
                accuracy: Location.Accuracy.High,
            });

            setLatitude(String(position.coords.latitude));
            setLongitude(String(position.coords.longitude));
        } catch (error) {
            console.warn('Failed to get current location', error);
            setSearchError('Unable to read your current location.');
        }
    };

    const handleSearch = async () => {
        const parsedLatitude = Number(latitude);
        const parsedLongitude = Number(longitude);
        const parsedRadius = Number(radiusKm || '10');

        if (!Number.isFinite(parsedLatitude) || !Number.isFinite(parsedLongitude)) {
            setSearchError('Enter a valid latitude and longitude.');
            return;
        }

        if (!Number.isFinite(parsedRadius) || parsedRadius <= 0) {
            setSearchError('Enter a radius greater than 0.');
            return;
        }

        setIsLoading(true);
        setSearchError('');

        try {
            const bloodTypeQuery = bloodType === 'Any' ? '' : `&blood_type=${encodeURIComponent(bloodType)}`;
            const response = await fetchWithAuth(
                `/donors/nearby/?latitude=${encodeURIComponent(String(parsedLatitude))}&longitude=${encodeURIComponent(String(parsedLongitude))}&radius=${encodeURIComponent(String(parsedRadius))}${bloodTypeQuery}`
            );
            const data = (await response.json()) as Partial<NearbyDonorsResponse> & { error?: string };

            if (!response.ok) {
                setSearchError(data.error ?? 'Could not find nearby donors.');
                setDonors([]);
                setSearchSummary(null);
                return;
            }

            setDonors(Array.isArray(data.donors) ? data.donors : []);
            setSearchSummary(data.search_params ?? null);
            await AsyncStorage.setItem(
                'donor_search_location',
                JSON.stringify({
                    latitude,
                    longitude,
                    radiusKm,
                    bloodType,
                })
            );
        } catch (error) {
            console.warn('Failed to search nearby donors', error);
            setSearchError('Could not search donors right now.');
            setDonors([]);
            setSearchSummary(null);
        } finally {
            setIsLoading(false);
        }
    };

    const openDirections = async (donor: NearbyDonor) => {
        const query = donor.latitude !== null && donor.longitude !== null
            ? `${donor.latitude},${donor.longitude}`
            : encodeURIComponent([donor.address, donor.city].filter(Boolean).join(', '));
        const url = `https://www.google.com/maps/search/?api=1&query=${query}`;
        const canOpen = await Linking.canOpenURL(url);
        if (canOpen) {
            await Linking.openURL(url);
        }
    };

    return (
        <View className="flex-1 bg-[#FAF7F4]">
            <StatusBar barStyle="dark-content" backgroundColor="#FAF7F4" />
            <ScrollView contentContainerStyle={{ paddingBottom: 36 }} className="flex-1">
                <View className="px-6 pt-10 pb-6">
                    <Text className="text-3xl font-bold text-gray-900">Find donors nearby</Text>
                    <Text className="text-sm text-gray-500 mt-2">
                        Search by location, then view available donors on a quick map preview.
                    </Text>
                </View>

                <View className="px-6 gap-4">
                    <View className="bg-white rounded-[28px] border border-gray-100 p-4 shadow-sm">
                        <Text className="text-base font-semibold text-gray-900 mb-3">Search filters</Text>

                        {searchError ? (
                            <View className="mb-3 rounded-2xl bg-red-50 border border-red-100 px-3 py-2">
                                <Text className="text-xs text-red-700">{searchError}</Text>
                            </View>
                        ) : null}

                        <View className="flex-row gap-3">
                            <View className="flex-1">
                                <Text className="text-[11px] font-semibold text-gray-500 mb-1">Latitude</Text>
                                <TextInput
                                    value={latitude}
                                    onChangeText={setLatitude}
                                    placeholder="23.8103"
                                    keyboardType="numeric"
                                    inputMode="decimal"
                                    className="bg-gray-50 border border-gray-200 rounded-2xl px-4 py-3 text-gray-900"
                                />
                            </View>
                            <View className="flex-1">
                                <Text className="text-[11px] font-semibold text-gray-500 mb-1">Longitude</Text>
                                <TextInput
                                    value={longitude}
                                    onChangeText={setLongitude}
                                    placeholder="90.4125"
                                    keyboardType="numeric"
                                    inputMode="decimal"
                                    className="bg-gray-50 border border-gray-200 rounded-2xl px-4 py-3 text-gray-900"
                                />
                            </View>
                        </View>

                        <View className="mt-3 flex-row gap-3">
                            <View className="flex-1">
                                <Text className="text-[11px] font-semibold text-gray-500 mb-1">Radius (km)</Text>
                                <TextInput
                                    value={radiusKm}
                                    onChangeText={setRadiusKm}
                                    placeholder="10"
                                    keyboardType="numeric"
                                    inputMode="decimal"
                                    className="bg-gray-50 border border-gray-200 rounded-2xl px-4 py-3 text-gray-900"
                                />
                            </View>
                            <View className="flex-1 justify-end">
                                <TouchableOpacity
                                    onPress={handleUseCurrentLocation}
                                    className="h-12.5 rounded-2xl bg-[#F4E8E5] border border-[#E6C9C3] items-center justify-center flex-row gap-2"
                                >
                                    <FontAwesome5 name="location-arrow" size={13} color="#A32D2D" solid />
                                    <Text className="text-sm font-semibold text-[#A32D2D]">Use my location</Text>
                                </TouchableOpacity>
                            </View>
                        </View>

                        <Text className="text-[11px] font-semibold text-gray-500 mt-4 mb-2">Blood group</Text>
                        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>
                            {BLOOD_GROUPS.map((group) => {
                                const selected = bloodType === group;
                                return (
                                    <TouchableOpacity
                                        key={group}
                                        onPress={() => setBloodType(group)}
                                        className={`px-4 py-2 rounded-full border ${
                                            selected ? 'bg-[#A32D2D] border-[#A32D2D]' : 'bg-gray-50 border-gray-200'
                                        }`}
                                    >
                                        <Text className={`text-xs font-semibold ${selected ? 'text-white' : 'text-gray-700'}`}>
                                            {group}
                                        </Text>
                                    </TouchableOpacity>
                                );
                            })}
                        </ScrollView>

                        <TouchableOpacity
                            onPress={handleSearch}
                            className="mt-4 bg-[#A32D2D] rounded-2xl py-3 items-center flex-row justify-center gap-2"
                            disabled={isLoading}
                        >
                            {isLoading ? (
                                <ActivityIndicator size="small" color="#fff" />
                            ) : (
                                <FontAwesome5 name="search" size={13} color="#fff" solid />
                            )}
                            <Text className="text-white font-semibold text-sm">
                                {isLoading ? 'Searching...' : 'Find nearby donors'}
                            </Text>
                        </TouchableOpacity>
                    </View>

                    {searchSummary ? (
                        <View className="bg-white rounded-[28px] border border-gray-100 p-4 shadow-sm">
                            <Text className="text-base font-semibold text-gray-900">Search summary</Text>
                            <Text className="text-xs text-gray-500 mt-1">
                                {searchSummary.radius_km} km around {searchSummary.latitude.toFixed(4)}, {searchSummary.longitude.toFixed(4)}
                            </Text>
                            <Text className="text-xs text-gray-500 mt-1">
                                Filter: {searchSummary.blood_type ?? 'Any blood group'}
                            </Text>
                            <Text className="text-xs font-semibold text-[#A32D2D] mt-2">
                                {donors.length} donor{donors.length === 1 ? '' : 's'} found
                            </Text>
                        </View>
                    ) : null}

                    {latitude && longitude && donors.length > 0 ? (
                        <MapPreview
                            userLatitude={Number(latitude)}
                            userLongitude={Number(longitude)}
                            donors={donors}
                            onOpenDirections={openDirections}
                        />
                    ) : null}

                    <View className="bg-white rounded-[28px] border border-gray-100 p-4 shadow-sm">
                        <Text className="text-base font-semibold text-gray-900 mb-3">Nearby donors</Text>

                        {donors.length === 0 ? (
                            <View className="py-8 items-center">
                                <View className="w-14 h-14 rounded-full bg-red-50 items-center justify-center mb-3">
                                    <FontAwesome5 name="users" size={18} color="#A32D2D" solid />
                                </View>
                                <Text className="text-sm font-semibold text-gray-900">No donors loaded yet</Text>
                                <Text className="text-xs text-gray-500 mt-1 text-center">
                                    Enter a location and tap search to see donors nearby.
                                </Text>
                            </View>
                        ) : (
                            <View className="gap-3">
                                {donors.map((donor) => (
                                    <View key={donor.id} className="rounded-2xl border border-gray-100 bg-gray-50 p-4">
                                        <View className="flex-row items-start justify-between">
                                            <View className="flex-1 pr-3">
                                                <Text className="text-base font-semibold text-gray-900">
                                                    {donor.first_name || donor.last_name
                                                        ? `${donor.first_name ?? ''} ${donor.last_name ?? ''}`.trim()
                                                        : donor.user_email}
                                                </Text>
                                                <Text className="text-xs text-gray-500 mt-1">
                                                    {donor.blood_group ?? 'Unknown group'} · {formatDistance(donor.distance_km)}
                                                </Text>
                                            </View>

                                            <View
                                                className="px-2.5 py-1 rounded-full"
                                                style={{ backgroundColor: donor.is_available ? '#DCFCE7' : '#E5E7EB' }}
                                            >
                                                <Text
                                                    className="text-[10px] font-semibold"
                                                    style={{ color: donor.is_available ? '#166534' : '#6B7280' }}
                                                >
                                                    {donor.is_available ? 'Available' : 'Unavailable'}
                                                </Text>
                                            </View>
                                        </View>

                                        <View className="flex-row flex-wrap gap-x-4 gap-y-1 mt-3">
                                            <Text className="text-xs text-gray-600">Rating {donor.rating.toFixed(1)}</Text>
                                            <Text className="text-xs text-gray-600">{donor.total_donations} donation{donor.total_donations === 1 ? '' : 's'}</Text>
                                            {donor.city ? <Text className="text-xs text-gray-600">{donor.city}</Text> : null}
                                        </View>

                                        {donor.address ? (
                                            <Text className="text-xs text-gray-500 mt-2">{donor.address}</Text>
                                        ) : null}

                                        <View className="flex-row gap-3 mt-3">
                                            {donor.phone_number ? (
                                                <TouchableOpacity
                                                    onPress={() => Linking.openURL(`tel:${donor.phone_number}`)}
                                                    className="flex-1 bg-white border border-gray-200 rounded-2xl py-2.5 items-center flex-row justify-center gap-2"
                                                >
                                                    <FontAwesome5 name="phone" size={12} color="#374151" solid />
                                                    <Text className="text-xs font-semibold text-gray-700">Call</Text>
                                                </TouchableOpacity>
                                            ) : null}

                                            <TouchableOpacity
                                                onPress={() => openDirections(donor)}
                                                className="flex-1 bg-[#A32D2D] rounded-2xl py-2.5 items-center flex-row justify-center gap-2"
                                            >
                                                <FontAwesome5 name="map-marker-alt" size={12} color="#fff" solid />
                                                <Text className="text-xs font-semibold text-white">Directions</Text>
                                            </TouchableOpacity>
                                        </View>
                                    </View>
                                ))}
                            </View>
                        )}
                    </View>
                </View>
            </ScrollView>
        </View>
    );
}