import {baseApi} from "@/lib/store/api"

export interface GuestMessage{
      id?: number,
      guest_name: string,
      guest_email: string,
      guest_message:string,
      created_at?: string,
      updated_at?: string,
}

export const guestMessageApi = baseApi.injectEndpoints({
      endpoints: (builder)=>({

            getGuestMessages: builder.query<GuestMessage[], void>({
                  query: () => ({ url: "/api/guests/messages" }),

            }),

            getGuestMessageById: builder.query<GuestMessage, number>({
                  query: (id) => ({ url: `/api/guests/messages/${id}` }),
            }),

            createGuestMessage: builder.mutation<string, GuestMessage>({
                  query: (guestMessage) => ({
                        url: "/api/guests/messages",
                        method: "POST",
                        data: guestMessage,
                  })
            }),



      })

});

export const {
      useGetGuestMessagesQuery,
      useGetGuestMessageByIdQuery,
      useCreateGuestMessageMutation,
} = guestMessageApi;