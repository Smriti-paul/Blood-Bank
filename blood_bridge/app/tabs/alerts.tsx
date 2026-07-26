import { useCallback, useEffect, useState } from 'react';
import type { ComponentProps } from 'react';
import {
    View,
    Text,
    TouchableOpacity,
    FlatList,
    RefreshControl,
    ActivityIndicator,
    StatusBar,
    Alert,
    Platform,
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { FontAwesome5 } from '@expo/vector-icons';

const API_BASE_URL =
    process.env.EXPO_PUBLIC_API_URL ??
    (Platform.OS === 'android' ? 'http://192.168.0.184:8000/api' : 'http://127.0.0.1:8000/api');

// Adjust this if your urls.py registers the notifications router under a different prefix.
const NOTIFICATIONS_BASE = '/notifications/notifications/';

type FontAwesome5Name = ComponentProps<typeof FontAwesome5>['name'];

type NotificationType =
    | 'request_opened'
    | 'request_fulfilled'
    | 'request_accepted'
    | 'request_rejected'
    | 'donation_match'
    | 'urgent_request'
    | 'profile_incomplete'
    | 'general';

type NotificationItem = {
    id: number;
    title: string;
    notification_type: NotificationType;
    is_read: boolean;
    created_at: string;
    // Only present once fetched via the detail endpoint (list responses omit it).
    message?: string;
    request_id?: number | null;
    actor_id?: number | null;
};

const TYPE_META: Record<NotificationType, { icon: FontAwesome5Name; color: string; bg: string }> = {
    request_opened: { icon: 'tint', color: '#dc2626', bg: 'bg-red-50' },
    request_fulfilled: { icon: 'check-circle', color: '#059669', bg: 'bg-emerald-50' },
    request_accepted: { icon: 'thumbs-up', color: '#2563eb', bg: 'bg-blue-50' },
    request_rejected: { icon: 'times-circle', color: '#6b7280', bg: 'bg-gray-100' },
    donation_match: { icon: 'heart', color: '#db2777', bg: 'bg-pink-50' },
    urgent_request: { icon: 'exclamation-triangle', color: '#d97706', bg: 'bg-amber-50' },
    profile_incomplete: { icon: 'user-edit', color: '#6b7280', bg: 'bg-gray-100' },
    general: { icon: 'bell', color: '#6b7280', bg: 'bg-gray-100' },
};

const formatRelativeTime = (iso: string): string => {
    const date = new Date(iso);
    const diffSec = Math.floor((Date.now() - date.getTime()) / 1000);

    if (diffSec < 60) return 'Just now';
    const diffMin = Math.floor(diffSec / 60);
    if (diffMin < 60) return `${diffMin}m ago`;
    const diffHour = Math.floor(diffMin / 60);
    if (diffHour < 24) return `${diffHour}h ago`;
    const diffDay = Math.floor(diffHour / 24);
    if (diffDay < 7) return `${diffDay}d ago`;
    return date.toLocaleDateString();
};

export default function AlertsScreen() {
    const [isLoading, setIsLoading] = useState(true);
    const [isRefreshing, setIsRefreshing] = useState(false);
    const [notifications, setNotifications] = useState<NotificationItem[]>([]);
    const [unreadCount, setUnreadCount] = useState(0);
    const [expandedId, setExpandedId] = useState<number | null>(null);
    const [loadingDetailId, setLoadingDetailId] = useState<number | null>(null);
    const [isMarkingAll, setIsMarkingAll] = useState(false);
    const [isClearing, setIsClearing] = useState(false);
    const [loadError, setLoadError] = useState('');

    const refreshAccessToken = useCallback(async () => {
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
    }, []);

    const buildAuthHeaders = useCallback((token: string | null, headersInit?: HeadersInit) => {
        const headers = new Headers(headersInit);
        headers.set('Content-Type', 'application/json');
        if (token) {
            headers.set('Authorization', `Bearer ${token}`);
        } else {
            headers.delete('Authorization');
        }
        return headers;
    }, []);

    const fetchWithAuth = useCallback(async (endpoint: string, options: RequestInit = {}) => {
        const token = await AsyncStorage.getItem('auth_access_token');
        const firstResponse = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers: buildAuthHeaders(token, options.headers),
        });

        if (firstResponse.status !== 401) {
            return firstResponse;
        }

        const nextToken = await refreshAccessToken();
        if (!nextToken) {
            return firstResponse;
        }

        return fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers: buildAuthHeaders(nextToken, options.headers),
        });
    }, [buildAuthHeaders, refreshAccessToken]);

    const loadNotifications = useCallback(async () => {
        try {
            setLoadError('');
            const [listResponse, countResponse] = await Promise.all([
                fetchWithAuth(NOTIFICATIONS_BASE),
                fetchWithAuth(`${NOTIFICATIONS_BASE}unread_count/`),
            ]);

            if (listResponse.ok) {
                const listData = await listResponse.json();
                setNotifications(Array.isArray(listData) ? listData : []);
            } else {
                setLoadError('Could not load notifications.');
            }

            if (countResponse.ok) {
                const countData = await countResponse.json();
                setUnreadCount(typeof countData?.unread_count === 'number' ? countData.unread_count : 0);
            }
        } catch (error) {
            console.warn('Failed to load notifications', error);
            setLoadError('Could not load notifications.');
        }
    }, [fetchWithAuth]);

    useEffect(() => {
        (async () => {
            setIsLoading(true);
            await loadNotifications();
            setIsLoading(false);
        })();
    }, [loadNotifications]);

    const onRefresh = async () => {
        setIsRefreshing(true);
        await loadNotifications();
        setIsRefreshing(false);
    };

    const markAsRead = async (id: number) => {
        setNotifications((prev) =>
            prev.map((item) => (item.id === id ? { ...item, is_read: true } : item))
        );
        setUnreadCount((prev) => Math.max(0, prev - 1));

        try {
            const response = await fetchWithAuth(`${NOTIFICATIONS_BASE}${id}/mark_as_read/`, {
                method: 'PATCH',
            });
            if (!response.ok) {
                throw new Error('mark_as_read failed');
            }
        } catch (error) {
            console.warn('Failed to mark notification as read', error);
        }
    };

    const toggleExpand = async (item: NotificationItem) => {
        if (expandedId === item.id) {
            setExpandedId(null);
            return;
        }

        setExpandedId(item.id);

        if (!item.is_read) {
            markAsRead(item.id);
        }

        if (item.message === undefined) {
            try {
                setLoadingDetailId(item.id);
                const response = await fetchWithAuth(`${NOTIFICATIONS_BASE}${item.id}/`);
                if (response.ok) {
                    const detail = await response.json();
                    setNotifications((prev) =>
                        prev.map((n) =>
                            n.id === item.id
                                ? {
                                      ...n,
                                      message: typeof detail?.message === 'string' ? detail.message : '',
                                      request_id: detail?.request_id ?? n.request_id,
                                      actor_id: detail?.actor_id ?? n.actor_id,
                                  }
                                : n
                        )
                    );
                }
            } catch (error) {
                console.warn('Failed to load notification detail', error);
            } finally {
                setLoadingDetailId(null);
            }
        }
    };

    const handleMarkAllAsRead = async () => {
        if (unreadCount === 0 || isMarkingAll) {
            return;
        }

        try {
            setIsMarkingAll(true);
            const response = await fetchWithAuth(`${NOTIFICATIONS_BASE}mark_all_as_read/`, {
                method: 'PATCH',
            });
            if (!response.ok) {
                Alert.alert('Update failed', 'Could not mark all notifications as read.');
                return;
            }
            setNotifications((prev) => prev.map((item) => ({ ...item, is_read: true })));
            setUnreadCount(0);
        } catch (error) {
            console.warn('Failed to mark all as read', error);
            Alert.alert('Update failed', 'Could not mark all notifications as read.');
        } finally {
            setIsMarkingAll(false);
        }
    };

    const handleClearAll = () => {
        if (notifications.length === 0 || isClearing) {
            return;
        }

        Alert.alert('Clear all notifications?', 'This cannot be undone.', [
            { text: 'Cancel', style: 'cancel' },
            {
                text: 'Clear all',
                style: 'destructive',
                onPress: async () => {
                    try {
                        setIsClearing(true);
                        const response = await fetchWithAuth(`${NOTIFICATIONS_BASE}clear_all/`, {
                            method: 'DELETE',
                        });
                        if (!response.ok) {
                            Alert.alert('Delete failed', 'Could not clear notifications.');
                            return;
                        }
                        setNotifications([]);
                        setUnreadCount(0);
                        setExpandedId(null);
                    } catch (error) {
                        console.warn('Failed to clear notifications', error);
                        Alert.alert('Delete failed', 'Could not clear notifications.');
                    } finally {
                        setIsClearing(false);
                    }
                },
            },
        ]);
    };

    const handleDeleteOne = async (item: NotificationItem) => {
        try {
            const response = await fetchWithAuth(
                `${NOTIFICATIONS_BASE}${item.id}/delete_notification/`,
                { method: 'DELETE' }
            );
            if (!response.ok) {
                Alert.alert('Delete failed', 'Could not delete this notification.');
                return;
            }
            setNotifications((prev) => prev.filter((n) => n.id !== item.id));
            if (!item.is_read) {
                setUnreadCount((prev) => Math.max(0, prev - 1));
            }
            if (expandedId === item.id) {
                setExpandedId(null);
            }
        } catch (error) {
            console.warn('Failed to delete notification', error);
            Alert.alert('Delete failed', 'Could not delete this notification.');
        }
    };

    if (isLoading) {
        return (
            <View className="flex-1 items-center justify-center bg-gray-50">
                <ActivityIndicator size="small" color="#dc2626" />
                <Text className="text-gray-500 text-sm mt-3">Loading alerts...</Text>
            </View>
        );
    }

    return (
        <View className="flex-1 bg-gray-50">
            <StatusBar barStyle="dark-content" backgroundColor="#f9fafb" />
            <FlatList
                data={notifications}
                keyExtractor={(item) => String(item.id)}
                refreshControl={
                    <RefreshControl refreshing={isRefreshing} onRefresh={onRefresh} tintColor="#dc2626" />
                }
                contentContainerStyle={{ paddingBottom: 32, flexGrow: 1 }}
                ListHeaderComponent={
                    <View className="px-6 pt-10 pb-4">
                        <View className="flex-row items-center justify-between">
                            <View>
                                <Text className="text-2xl font-bold text-gray-900">Alerts</Text>
                                <Text className="text-sm text-gray-500 mt-1">
                                    {unreadCount > 0 ? `${unreadCount} unread` : 'All caught up'}
                                </Text>
                            </View>
                            {unreadCount > 0 ? (
                                <View className="w-7 h-7 rounded-full bg-red-600 items-center justify-center">
                                    <Text className="text-white text-xs font-bold">
                                        {unreadCount > 99 ? '99+' : unreadCount}
                                    </Text>
                                </View>
                            ) : null}
                        </View>

                        {loadError ? (
                            <Text className="text-xs text-red-600 mt-3">{loadError}</Text>
                        ) : null}

                        {notifications.length > 0 ? (
                            <View className="flex-row gap-3 mt-4">
                                <TouchableOpacity
                                    onPress={handleMarkAllAsRead}
                                    disabled={unreadCount === 0 || isMarkingAll}
                                    className={`flex-1 rounded-2xl py-2.5 items-center border-2 ${
                                        unreadCount === 0 ? 'border-gray-100 bg-gray-50' : 'border-gray-200 bg-white'
                                    }`}
                                >
                                    <Text
                                        className={`text-xs font-semibold ${
                                            unreadCount === 0 ? 'text-gray-300' : 'text-gray-700'
                                        }`}
                                        numberOfLines={1}
                                    >
                                        {isMarkingAll ? 'Marking...' : 'Mark all read'}
                                    </Text>
                                </TouchableOpacity>
                                <TouchableOpacity
                                    onPress={handleClearAll}
                                    disabled={isClearing}
                                    className="flex-1 rounded-2xl py-2.5 items-center border-2 border-gray-200 bg-white"
                                >
                                    <Text className="text-xs font-semibold text-red-600" numberOfLines={1}>
                                        {isClearing ? 'Clearing...' : 'Clear all'}
                                    </Text>
                                </TouchableOpacity>
                            </View>
                        ) : null}
                    </View>
                }
                ListEmptyComponent={
                    <View className="flex-1 items-center justify-center px-6 py-16">
                        <Text className="text-3xl mb-2">🔔</Text>
                        <Text className="text-sm text-gray-500">No alerts yet.</Text>
                    </View>
                }
                renderItem={({ item }) => {
                    const meta = TYPE_META[item.notification_type] ?? TYPE_META.general;
                    const isExpanded = expandedId === item.id;

                    return (
                        <View className="px-6">
                            <TouchableOpacity
                                onPress={() => toggleExpand(item)}
                                activeOpacity={0.7}
                                className={`bg-white rounded-2xl border p-4 mb-3 ${
                                    item.is_read ? 'border-gray-100' : 'border-red-100'
                                }`}
                            >
                                <View className="flex-row items-center">
                                    <View className={`w-10 h-10 rounded-full items-center justify-center ${meta.bg}`}>
                                        <FontAwesome5 name={meta.icon} size={14} color={meta.color} solid />
                                    </View>
                                    <View className="flex-1 ml-3">
                                        <View className="flex-row items-center gap-2">
                                            {!item.is_read ? (
                                                <View className="w-1.5 h-1.5 rounded-full bg-red-600" />
                                            ) : null}
                                            <Text
                                                className={`text-sm flex-1 ${
                                                    item.is_read ? 'text-gray-600 font-medium' : 'text-gray-900 font-bold'
                                                }`}
                                                numberOfLines={isExpanded ? undefined : 2}
                                            >
                                                {item.title}
                                            </Text>
                                        </View>
                                        <Text className="text-xs text-gray-400 mt-1">
                                            {formatRelativeTime(item.created_at)}
                                        </Text>
                                    </View>
                                    <TouchableOpacity
                                        onPress={() => handleDeleteOne(item)}
                                        hitSlop={{ top: 8, bottom: 8, left: 8, right: 8 }}
                                        className="pl-2"
                                    >
                                        <FontAwesome5 name="trash-alt" size={13} color="#d1d5db" />
                                    </TouchableOpacity>
                                </View>

                                {isExpanded ? (
                                    <View className="mt-3 pt-3 border-t border-gray-100">
                                        {loadingDetailId === item.id ? (
                                            <ActivityIndicator size="small" color="#dc2626" />
                                        ) : (
                                            <Text className="text-xs text-gray-600 leading-5">
                                                {item.message || 'No additional details.'}
                                            </Text>
                                        )}
                                    </View>
                                ) : null}
                            </TouchableOpacity>
                        </View>
                    );
                }}
            />
        </View>
    );
}
