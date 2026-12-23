import { signInWithPhoneNumber } from '@react-native-firebase/auth';
import { fireEvent, render, screen, waitFor } from '@testing-library/react-native';

import Login from '../app/login';
import i18n from '../src/i18n';

const mockStore = new Map<string, string>();
jest.mock('expo-secure-store', () => ({
  getItemAsync: async (key: string) => mockStore.get(key) ?? null,
  setItemAsync: async (key: string, value: string) => void mockStore.set(key, value),
}));
jest.mock('@react-native-firebase/auth', () => ({
  getAuth: () => ({ currentUser: null }),
  signInWithPhoneNumber: jest.fn(),
}));
jest.mock('expo-localization', () => ({ getLocales: () => [{ languageCode: 'en' }] }));

const send = signInWithPhoneNumber as jest.Mock;
const confirm = jest.fn();

beforeEach(async () => {
  mockStore.clear();
  send.mockReset().mockResolvedValue({ confirm });
  confirm.mockReset().mockResolvedValue({});
  await i18n.changeLanguage('en');
});

const enterPhone = async (phone: string) => {
  await fireEvent.changeText(screen.getByLabelText('Mobile number'), phone);
  await fireEvent.press(screen.getByText('Send code'));
};

it('sends one SMS, then confirms the code', async () => {
  await render(<Login />);
  await enterPhone('98765 43210');
  await screen.findByText('Enter the code sent to +919876543210');
  expect(send).toHaveBeenCalledTimes(1);
  expect(send.mock.calls[0][1]).toBe('+919876543210');

  const resend = screen.getByText(/Send again in/);
  await fireEvent.press(resend);
  expect(send).toHaveBeenCalledTimes(1);

  await fireEvent.changeText(screen.getByLabelText('6-digit code'), '123456');
  await fireEvent.press(screen.getByText('Log in'));
  await waitFor(() => expect(confirm).toHaveBeenCalledWith('123456'));
});

it('never sends an SMS to a number that is not an Indian mobile', async () => {
  await render(<Login />);
  await enterPhone('+1 202 555 0123');
  await screen.findByText(/Enter a 10-digit Indian mobile number/);
  expect(send).not.toHaveBeenCalled();
});

it('still limits sends after the app restarts', async () => {
  mockStore.set('sms-sends', JSON.stringify([Date.now() - 1000]));
  await render(<Login />);
  await screen.findByText(/Send again in/);
  expect(screen.queryByText('Send code')).toBeNull();
});

it('says so when the free plan refuses a real SMS', async () => {
  send.mockRejectedValue(new Error('An internal error: BILLING_NOT_ENABLED'));
  await render(<Login />);
  await enterPhone('9876543210');
  await screen.findByText(/SMS is not switched on yet/);
});
